from __future__ import annotations

import argparse
import csv
import hashlib
import json
import os
import queue
import random
import sys
import threading
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Sequence, Tuple

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

from experiment import __version__, analyze, config_builder, items as items_mod, judge, levels, metrics_det, oc_runner, skills_repo, util

DEFAULT_MODEL = "opencode/big-pickle"
CONDITIONS = ("skills", "no_skills")


def _csv_write_atomic(path: Path, rows: Sequence[Dict[str, Any]], fieldnames: Sequence[str]) -> None:
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_name(p.name + ".tmp.%d" % os.getpid())
    with open(str(tmp), "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(fieldnames), extrasaction="ignore", lineterminator="\n")
        w.writeheader()
        for r in rows:
            clean = {}
            for k in fieldnames:
                v = r.get(k)
                if isinstance(v, (list, dict)):
                    v = json.dumps(v, ensure_ascii=False)
                clean[k] = v
            w.writerow(clean)
    os.replace(str(tmp), str(p))


class RunLogger:
    def __init__(self, log_path: Optional[Path] = None):
        self.lock = threading.Lock()
        self.log_path = Path(log_path) if log_path is not None else None
        if self.log_path is not None:
            self.log_path.parent.mkdir(parents=True, exist_ok=True)

    def __call__(self, msg: str) -> None:
        line = "[%s] %s" % (time.strftime("%H:%M:%S"), msg)
        with self.lock:
            print(line, flush=True)
            if self.log_path is not None:
                with open(str(self.log_path), "a", encoding="utf-8") as f:
                    f.write(line + "\n")


class LiveMonitor:
    def __init__(
        self,
        run_dir: Path,
        manifest: Dict[str, Any],
        items_by_id: Dict[str, Dict[str, Any]],
        skill_corpus: Dict[str, str],
        judge_backend: str,
        judge_model_eff: str,
        log_fn: Callable[[str], None],
        judge_queue_size_fn: Optional[Callable[[], int]] = None,
    ):
        self.run_dir = Path(run_dir)
        self.manifest = manifest
        self.items_by_id = items_by_id
        self.skill_corpus = skill_corpus
        self.judge_backend = judge_backend
        self.judge_model_eff = judge_model_eff
        self.log_fn = log_fn
        self.judge_queue_size_fn = judge_queue_size_fn
        self.catalog = metrics_det.load_catalog()
        self.lock = threading.RLock()
        self.phase = "running"
        self.t0 = time.monotonic()
        self.base_elapsed = float(manifest.get("accumulated_elapsed_s") or 0.0)
        self.answers: Dict[str, Dict[str, Any]] = {}
        self.judges: Dict[str, Dict[str, Any]] = {}
        self._score_cache: Dict[Tuple[str, str, str], Dict[str, Any]] = {}
        self.last_completed_task: Optional[str] = None
        self.last_judged_task: Optional[str] = None

        for t in manifest.get("tasks", []):
            tid = t["task_id"]
            cond = t.get("condition") or "unknown"
            candidates = [
                self.run_dir / "answers" / cond / (tid + ".json"),
                self.run_dir / "answers" / (tid + ".json"),
            ]
            ap = next((p for p in candidates if p.is_file()), None)
            if ap is not None:
                try:
                    ans = util.read_json(ap)
                    self.answers[tid] = ans
                    if isinstance(ans.get("judge"), dict):
                        self.judges[tid] = ans["judge"]
                except Exception as exc:
                    self.log_fn("No se pudo leer answer previo %s: %s" % (tid, exc))
            jp = self.run_dir / "judgments" / (tid + ".json")
            if jp.is_file():
                try:
                    self.judges[tid] = util.read_json(jp)
                except Exception as exc:
                    self.log_fn("No se pudo leer judgment previo %s: %s" % (tid, exc))

    def elapsed_s(self) -> float:
        return round(self.base_elapsed + (time.monotonic() - self.t0), 2)

    def _j_valid(self, tid: str) -> bool:
        ans = self.answers.get(tid) or {}
        jrec = self.judges.get(tid)
        if not ans or ans.get("status") != "ok" or not str(ans.get("response_text") or "").strip():
            return False
        sha = ans.get("response_sha256") or util.sha256_text(ans.get("response_text") or "")
        return judge.is_judgment_valid(jrec, sha, self.judge_backend, self.judge_model_eff, ans.get("level"))

    def _metrics_for(self, t: Dict[str, Any]) -> Tuple[Dict[str, Any], str, str, bool]:
        tid = t["task_id"]
        ans = self.answers.get(tid)
        status_ok = bool(ans and ans.get("status") == "ok" and str(ans.get("response_text") or "").strip())
        if not status_ok:
            return {}, "no_declarado", (ans.get("status") if ans else "pending") or "pending", False
        resp_sha = ans.get("response_sha256") or util.sha256_text(ans["response_text"])
        jrec = self.judges.get(tid)
        jvalid = self._j_valid(tid)
        j_key = (jrec.get("judged_at", "") + ":" + str(jrec.get("judge_raw_score"))) if (jvalid and jrec) else "no_judge"
        ck = (tid, resp_sha, j_key)
        sc = self._score_cache.get(ck)
        if sc is None:
            tok = ans.get("tokens") if isinstance(ans.get("tokens"), dict) else {}
            op = {"tokens": tok, "tokens_output": tok.get("output") if isinstance(tok, dict) else None}
            sc = metrics_det.score_response(
                ans["level"], self.items_by_id.get(t["item_id"]) or {}, ans["response_text"],
                operational=op, judge_score=(jrec if jvalid else None),
                skill_corpus=self.skill_corpus, catalog=self.catalog,
            )
            self._score_cache[ck] = sc
        return sc.get("metrics") or {}, sc.get("inferred_level") or "no_declarado", "ok", jvalid

    def write_snapshot(self, phase: Optional[str] = None) -> Dict[str, Any]:
        with self.lock:
            if phase is not None:
                self.phase = phase
            tasks = self.manifest.get("tasks", [])
            total = len(tasks)
            resp_ok = 0
            resp_err = 0
            resp_pend = 0
            j_valid = 0
            j_err = 0
            j_notrun = 0
            rows: List[Dict[str, Any]] = []
            for t in tasks:
                tid = t["task_id"]
                ans = self.answers.get(tid)
                if ans is None:
                    resp_pend += 1
                elif ans.get("status") == "ok" and str(ans.get("response_text") or "").strip():
                    resp_ok += 1
                else:
                    resp_err += 1
                mmap, inf_lbl, st_str, jvalid = self._metrics_for(t)
                if st_str == "ok":
                    jf = self.run_dir / "judgments" / (tid + ".json")
                    if jvalid:
                        j_valid += 1
                    elif self.judges.get(tid) is not None and (self.judges.get(tid) or {}).get("status") == "error":
                        j_err += 1
                    elif jf.is_file():
                        j_notrun += 1
                    else:
                        j_notrun += 1
                for mid in levels.GENERIC_METRICS:
                    e = mmap.get(mid) or {}
                    rows.append({
                        "task_id": tid,
                        "level": t["level"],
                        "item_id": t["item_id"],
                        "condition": t["condition"],
                        "rep": t["rep"],
                        "metric_id": mid,
                        "value": e.get("value") if st_str == "ok" else None,
                        "det_score": e.get("det_score") if st_str == "ok" else None,
                        "coincide": e.get("coincide") if st_str == "ok" else None,
                        "inferred_level": inf_lbl,
                        "expected_inferred_level": levels.EXPECTED_INFERRED_LEVEL_BY_LEVEL[t["level"]],
                        "status": st_str,
                        "target_rule": (
                            "%s %s" % (e.get("operator"), e.get("target"))
                            if mid != "response_tokens" else "between [750, 2100]"
                        ),
                    })
            status_doc = {
                "run_id": self.manifest.get("run_id"),
                "run_dir": str(self.run_dir.resolve()),
                "phase": self.phase,
                "mock": bool(self.manifest.get("mock")),
                "updated_at": util.utc_now_iso(),
                "elapsed_s": self.elapsed_s(),
                "total_tasks": total,
                "responses_ok": resp_ok,
                "responses_error": resp_err,
                "responses_pending": resp_pend,
                "judgments_valid": j_valid,
                "judgments_error": j_err,
                "judgments_pending": max(0, resp_ok - j_valid),
                "judge_queue_size": self.judge_queue_size_fn() if self.judge_queue_size_fn else 0,
                "last_completed_task": self.last_completed_task,
                "last_judged_task": self.last_judged_task,
            }
            util.write_json_atomic(self.run_dir / "run_status.json", status_doc)
            _csv_write_atomic(self.run_dir / "live_metrics_long.csv", rows, [
                "task_id", "level", "item_id", "condition", "rep", "metric_id", "value", "det_score",
                "coincide", "inferred_level", "expected_inferred_level", "status", "target_rule",
            ])
            return status_doc

    def _answer_path(self, ans: Dict[str, Any]) -> Path:
        cond = ans.get("condition") or "unknown"
        return self.run_dir / "answers" / cond / ("%s.json" % ans.get("task_id"))

    def _answer_md_path(self, ans: Dict[str, Any]) -> Path:
        cond = ans.get("condition") or "unknown"
        return self.run_dir / "answers" / cond / ("%s.md" % ans.get("task_id"))

    def save_answer(self, tid: str, ans: Dict[str, Any]) -> None:
        with self.lock:
            self.answers[tid] = ans
            util.write_json_atomic(self._answer_path(ans), ans)
            resp_txt = ans.get("response_text") or ""
            md_body = "# Respuesta %s\n\n- Estado: `%s` · Ítem: `%s` · Brazo: `%s` · Repetición: `%s`\n\n---\n\n%s\n" % (
                tid, ans.get("status"), ans.get("item_id"), ans.get("condition"), ans.get("rep"),
                resp_txt if resp_txt else ("Sin respuesta válida. Error: %s (%s)" % (ans.get("error_kind"), ans.get("error_message"))),
            )
            util.write_text_atomic(self._answer_md_path(ans), md_body)
            self.last_completed_task = tid
            self.write_snapshot()

    def save_judgment(self, tid: str, jrec: Dict[str, Any]) -> None:
        with self.lock:
            self.judges[tid] = jrec
            util.write_json_atomic(self.run_dir / "judgments" / (tid + ".json"), jrec)
            ans = self.answers.get(tid)
            if ans is not None:
                jvalid = self._j_valid(tid)
                tok = ans.get("tokens") if isinstance(ans.get("tokens"), dict) else {}
                sc = metrics_det.score_response(
                    ans["level"], self.items_by_id.get(ans["item_id"]) or {}, ans.get("response_text") or "",
                    operational={"tokens": tok, "tokens_output": tok.get("output")} if tok else {},
                    judge_score=(jrec if jvalid else None), skill_corpus=self.skill_corpus, catalog=self.catalog,
                )
                ans2 = dict(ans)
                ans2["judge"] = jrec
                ans2["metrics_result"] = sc
                self.answers[tid] = ans2
                util.write_json_atomic(self._answer_path(ans2), ans2)
            self.last_judged_task = tid
            self.write_snapshot()


class JudgeWorker:
    def __init__(
        self,
        monitor: LiveMonitor,
        judge_backend: str,
        judge_model_pass: str,
        judge_ollama_url: str,
        judge_timeout_s: float,
        log_fn: Callable[[str], None],
        stop_event: threading.Event,
    ):
        self.monitor = monitor
        self.judge_backend = judge_backend
        self.judge_model_pass = judge_model_pass
        self.judge_ollama_url = judge_ollama_url
        self.judge_timeout_s = judge_timeout_s
        self.log = log_fn
        self.stop_event = stop_event
        self.q: "queue.Queue[Optional[str]]" = queue.Queue()
        self.queued_tids = set()
        self.q_lock = threading.Lock()
        self.thread = threading.Thread(target=self._loop, name="judge-worker", daemon=True)
        self.started = False

    def start(self) -> None:
        if not self.started:
            self.started = True
            self.thread.start()

    def queue_size(self) -> int:
        return self.q.qsize()

    def submit(self, tid: str) -> bool:
        with self.q_lock:
            if tid in self.queued_tids:
                return False
            self.queued_tids.add(tid)
        self.q.put(tid)
        return True

    def finish(self, timeout: Optional[float] = None) -> None:
        if self.started:
            self.q.put(None)
            self.thread.join(timeout=timeout)

    def abort_pending(self) -> None:
        while True:
            try:
                t = self.q.get_nowait()
            except queue.Empty:
                break
            if t is not None:
                with self.q_lock:
                    self.queued_tids.discard(t)
            self.q.task_done()

    def _loop(self) -> None:
        while True:
            try:
                tid = self.q.get(timeout=0.5)
            except queue.Empty:
                if self.stop_event.is_set():
                    break
                continue
            if tid is None:
                self.q.task_done()
                break
            try:
                if not self.stop_event.is_set():
                    self._judge_one(tid)
            except Exception as exc:
                self.log("[JUEZ ERROR] %s: %s" % (tid, exc))
            finally:
                with self.q_lock:
                    self.queued_tids.discard(tid)
                self.q.task_done()

    def _judge_one(self, tid: str) -> None:
        with self.monitor.lock:
            ans = dict(self.monitor.answers.get(tid) or {})
        if not ans or ans.get("status") != "ok" or not str(ans.get("response_text") or "").strip():
            return
        item = self.monitor.items_by_id.get(ans["item_id"])
        if item is None:
            return
        t0 = time.time()
        jrec = judge.judge_response(
            ans["level"], item, ans["response_text"],
            backend=self.judge_backend, model=self.judge_model_pass,
            ollama_url=self.judge_ollama_url, timeout_s=self.judge_timeout_s,
            log_fn=lambda m: self.log("[JUEZ %s] %s" % (tid, m)),
        )
        self.monitor.save_judgment(tid, jrec)
        valid = judge.is_judgment_valid(
            jrec, ans.get("response_sha256") or util.sha256_text(ans["response_text"]),
            self.judge_backend, self.monitor.judge_model_eff, ans["level"],
        )
        self.log(
            "[JUEZ] %s status=%s score=%s valido=%s wall_s=%.1f" % (
                tid, jrec.get("status"), jrec.get("judge_raw_score"), valid, time.time() - t0,
            )
        )


def _mock_elaboration_filler(level: str) -> str:
    if level == "L5":
        return (
            "En esta decision arquitectonica el contrato de servicio mantiene trazabilidad con los indicadores de negocio, "
            "la particion funcional entre etapas clasicas y el modulo candidato, el verificador clasico, el plan de respaldo, "
            "la incertidumbre, la linea base y los criterios de viabilidad Go condicional con umbrales medibles y responsables asignados."
        )
    return (
        "En el diseno algoritmico mantenemos la codificacion principal con penalizacion calibrada y post-seleccion, los bloques "
        "funcionales con interfaces logicas, la simbologia de operadores, el presupuesto de qubits logicos, la profundidad acotada, "
        "el escalado al duplicar la instancia, la condicion de parada por convergencia y la tolerancia de post-seleccion documentada."
    )


def build_mock_response(
    level: str,
    item: Dict[str, Any],
    condition: str,
    seed: int,
    task_id: str,
    catalog: Dict[str, Any],
) -> Tuple[str, List[str], int]:
    digest = int(hashlib.sha256(("%d:%s" % (seed, task_id)).encode("utf-8")).hexdigest()[:8], 16)
    rng = random.Random(digest)
    grp = levels.SKILL_GROUP_BY_LEVEL[level]
    other_grp = levels.SKILL_GROUP_BY_LEVEL["L4" if level == "L5" else "L5"]
    els = (catalog.get("skill_profiles") or {}).get(grp, {}).get("expected_elements") or []
    reqs = item.get("requirements") or []

    if condition == "skills":
        skills_to_load = [sid for sid in levels.SKILLS_BY_LEVEL[level] if sid in (item.get("primary_skill"),) or rng.random() < 0.5]
        if item.get("primary_skill") and item["primary_skill"] not in skills_to_load:
            skills_to_load.insert(0, item["primary_skill"])
        if not skills_to_load:
            skills_to_load = list(levels.SKILLS_BY_LEVEL[level][:2])
        parts = ["NIVEL_INFERIDO: " + grp, ""]
        parts.append("1. Planteamiento y alcance segun las pautas del nivel")
        for el in els[:5]:
            parts.append("- " + str(el.get("sample") or ""))
        parts.append("2. Estructura, decisiones y mecanismos del nivel")
        for el in els[5:]:
            parts.append("- " + str(el.get("sample") or ""))
        if level == "L4":
            parts.append("```pseudocodigo")
            parts.append("PrepararSuperposicion(n)")
            parts.append("AplicarOperador(U_C)")
            parts.append("theta = Actualizar(theta)")
            parts.append("hasta Convergencia(tolerancia)")
            parts.append("```")
        parts.append("Trazabilidad de requisitos del usuario:")
        for r in reqs:
            parts.append("- %s: %s" % (r.get("id", "R?"), r.get("sample", "")))
        parts.append(
            "Invariantes preservados: INV1 conserva las restricciones duras del enunciado; INV2 mantiene la verificacion "
            "independiente de resultados; INV3 asegura trazabilidad de cada decision; INV4 fija los umbrales de aceptacion."
        )
        filler = _mock_elaboration_filler(level)
        while len(" ".join(parts).split()) < 840:
            parts.append(filler)
        text = "\n".join(parts)
        tok_out = int(round(len(text.split()) * 1.35))
        return text, skills_to_load, tok_out

    mode = rng.choice(["correct", "wrong", "missing"])
    if mode == "correct":
        parts = ["NIVEL_INFERIDO: " + grp, ""]
    elif mode == "wrong":
        parts = ["NIVEL_INFERIDO: " + other_grp, ""]
    else:
        parts = ["Respuesta directa al planteamiento:"]
    chosen_els = rng.sample(els, min(len(els), rng.choice([1, 2]))) if els else []
    for el in chosen_els:
        parts.append(str(el.get("sample") or ""))
    chosen_reqs = rng.sample(reqs, min(len(reqs), rng.choice([1, 2, 3]))) if reqs else []
    for r in chosen_reqs:
        parts.append("- %s" % r.get("sample", ""))
    if rng.random() < 0.65:
        if level == "L5":
            parts.append("familia seleccionada: QAOA. Ademas usamos qiskit y ejecutamos qc.h(0) en el circuito.")
        else:
            parts.append("Ejemplo de circuito:\nimport qiskit\nfrom qiskit import QuantumCircuit\nqc = QuantumCircuit(4)\nqc.h(0)\nqc.cx(0, 1)")
    target_words = rng.randint(410, 780)
    filler = (
        "Se describe de forma general el problema planteado por el usuario con consideraciones varias sobre organizacion "
        "del trabajo, coordinacion de equipos, revision de resultados y comunicacion de avances al grupo interesado sin "
        "entrar en especificaciones detalladas."
    )
    body = "\n".join(parts)
    while len(body.split()) < target_words:
        parts.append(filler)
        body = "\n".join(parts)
    tok_out = int(round(len(body.split()) * 1.35))
    return body, [], tok_out


def mock_run_once(
    level: str,
    item: Dict[str, Any],
    condition: str,
    seed: int,
    task_id: str,
    catalog: Dict[str, Any],
    raw_jsonl_path: Path,
    stderr_log_path: Path,
) -> Dict[str, Any]:
    text, skills_to_load, tok_out = build_mock_response(level, item, condition, seed, task_id, catalog)
    sid = "mock-" + task_id
    events: List[Dict[str, Any]] = []
    for sk in skills_to_load:
        events.append({
            "type": "tool_use",
            "sessionID": sid,
            "part": {
                "type": "tool",
                "tool": "skill",
                "sessionID": sid,
                "state": {"status": "completed", "input": {"name": sk}, "output": "loaded mock skill"},
            },
        })
    events.append({"type": "text", "sessionID": sid, "part": {"type": "text", "text": text, "sessionID": sid}})
    events.append({
        "type": "step_finish",
        "sessionID": sid,
        "part": {
            "type": "step-finish",
            "tokens": {"input": 1800, "output": tok_out, "reasoning": 0, "total": 1800 + tok_out},
            "cost": 0.0,
        },
    })
    raw = "\n".join(json.dumps(ev, ensure_ascii=False) for ev in events) + "\n"
    util.write_text_atomic(raw_jsonl_path, raw)
    util.write_text_atomic(stderr_log_path, "")
    parsed = oc_runner.parse_opencode_jsonl(raw, level)
    out = dict(parsed)
    out.update({
        "status": "ok",
        "error_kind": None,
        "returncode": 0,
        "timed_out": False,
        "quota_detected": False,
        "rate_limit_detected": False,
        "error_message": None,
        "wall_s": round(0.25 + tok_out / 2500.0, 3),
        "exec_wall_s": round(0.25 + tok_out / 2500.0, 3),
        "stdout_tail": raw[-4000:],
        "stderr_tail": "",
    })
    return out


def _task_already_ok(monitor: LiveMonitor, task: Dict[str, Any]) -> bool:
    ans = monitor.answers.get(task["task_id"])
    if not ans or ans.get("status") != "ok" or not str(ans.get("response_text") or "").strip():
        return False
    return ans.get("prompt_sha256") == task.get("prompt_sha256")


def _run_opencode_phase(
    run_dir: Path,
    manifest: Dict[str, Any],
    monitor: LiveMonitor,
    prompts_by_item: Dict[str, str],
    model: str,
    temperature: float,
    max_steps: int,
    mock: bool,
    concurrency: int,
    timeout_s: float,
    max_retries: int,
    max_rate_retries: int,
    wait_for_quota: bool,
    quota_wait_minutes: float,
    max_quota_waits: int,
    seed: int,
    judge_worker: JudgeWorker,
    stop_event: threading.Event,
    log: RunLogger,
    selected_task_ids: Optional[Sequence[str]] = None,
    force_run: bool = False,
) -> None:
    run_id = str(manifest.get("run_id") or run_dir.name)
    snap_skills = skills_repo.load_snapshot_skills(run_dir, "L5")
    exe = None if mock else config_builder.find_opencode_exe()
    if not mock and not exe:
        raise RuntimeError("No se encontró opencode.exe. Define OPENCODE_BIN o instala OpenCode.")
    catalog = metrics_det.load_catalog()

    tasks_to_run: List[Dict[str, Any]] = []
    sel_set = set(selected_task_ids) if selected_task_ids is not None else None
    for t in manifest.get("tasks", []):
        if sel_set is not None and t["task_id"] not in sel_set:
            continue
        if not force_run and _task_already_ok(monitor, t):
            continue
        tasks_to_run.append(t)

    log("Tareas OpenCode pendientes de ejecutar: %d (ya OK: %d, total corrida: %d)" % (
        len(tasks_to_run), len(manifest.get("tasks", [])) - len(tasks_to_run), len(manifest.get("tasks", []))
    ))

    for t in manifest.get("tasks", []):
        if _task_already_ok(monitor, t) and not monitor._j_valid(t["task_id"]):
            judge_worker.submit(t["task_id"])

    def run_task(task: Dict[str, Any]) -> None:
        if stop_event.is_set():
            return
        tid = task["task_id"]
        lvl = task["level"]
        cond = task["condition"]
        item = monitor.items_by_id[task["item_id"]]
        full_prompt = prompts_by_item[task["item_id"]]
        prompt_sha = task.get("prompt_sha256") or util.sha256_text(full_prompt)
        started_iso = util.utc_now_iso()
        t0 = time.time()
        log("[INICIO] %s (nivel=%s, brazo=%s)" % (tid, lvl, cond))

        task_idx = 0
        for idx, mt in enumerate(manifest.get("tasks", [])):
            if mt["task_id"] == tid:
                task_idx = idx
                break

        def attempt_fn(attempt_no: int) -> Dict[str, Any]:
            raw_jsonl = run_dir / "raw" / tid / ("attempt_%02d.jsonl" % attempt_no)
            stderr_log = run_dir / "raw" / tid / ("attempt_%02d.stderr.log" % attempt_no)
            sandbox_base = config_builder.SANDBOX_ROOT / run_id / tid
            sandbox_path, warns = config_builder.prepare_sandbox(sandbox_base, lvl, cond, snap_skills)
            if warns and attempt_no == 1:
                for w in warns:
                    log("[WARN SANDBOX %s] %s" % (tid, w))
            if mock:
                return mock_run_once(lvl, item, cond, seed, tid, catalog, raw_jsonl, stderr_log)
            env = config_builder.build_env(lvl, model, temperature, max_steps, condition=cond)
            cmd = config_builder.build_opencode_command(exe, sandbox_path, model, full_prompt, tid)
            return oc_runner.run_once(cmd, sandbox_path, env, timeout_s, lvl, raw_jsonl, stderr_log)

        try:
            res = oc_runner.run_with_retries(
                attempt_fn, lvl,
                max_retries=max_retries,
                max_rate_retries=max_rate_retries,
                wait_for_quota=wait_for_quota,
                quota_wait_minutes=quota_wait_minutes,
                max_quota_waits=max_quota_waits,
                base_backoff_s=20.0,
                max_backoff_s=300.0,
                rng=random.Random(seed * 1009 + task_idx * 31 + 7),
                log_fn=lambda m: log("[%s] %s" % (tid, m)),
                stop_check=stop_event.is_set,
                on_attempt_done=lambda r, n: log(
                    "[%s intento %d] status=%s kind=%s wall=%.1fs skills=%s" % (
                        tid, n, r.get("status"), r.get("error_kind"),
                        float(r.get("wall_s") or 0.0), ",".join(r.get("skills_loaded") or []),
                    )
                ),
            )
        except Exception as exc:
            res = {
                "status": "error", "error_kind": "runner_exception", "error_message": str(exc),
                "response_text": "", "tokens": {}, "skills_loaded": [], "skills_loaded_count": 0,
                "attempts_history": [], "wall_s": round(time.time() - t0, 3),
            }

        resp_text = res.get("response_text") or ""
        tok = res.get("tokens") if isinstance(res.get("tokens"), dict) else {}
        ans_rec: Dict[str, Any] = {
            "task_id": tid,
            "item_id": task["item_id"],
            "level": lvl,
            "condition": cond,
            "rep": task["rep"],
            "status": res.get("status"),
            "error_kind": res.get("error_kind"),
            "error_message": res.get("error_message"),
            "returncode": res.get("returncode"),
            "timed_out": bool(res.get("timed_out")),
            "model": model,
            "mock": bool(mock),
            "prompt_sha256": prompt_sha,
            "response_text": resp_text,
            "all_text": res.get("all_text") or "",
            "response_sha256": util.sha256_text(resp_text),
            "skills_loaded": res.get("skills_loaded") or [],
            "skills_loaded_count": res.get("skills_loaded_count") or 0,
            "skill_invocations": res.get("skill_invocations") or 0,
            "skill_attempts": res.get("skill_attempts") or 0,
            "skill_invoked": bool(res.get("skill_invoked")),
            "any_skill_invoked": bool(res.get("any_skill_invoked")),
            "off_level_skills_loaded": res.get("off_level_skills_loaded") or [],
            "tool_calls": res.get("tool_calls") or {},
            "tokens": tok,
            "cost": res.get("cost") or 0.0,
            "steps": res.get("steps") or 0,
            "session_id": res.get("session_id"),
            "wall_s": res.get("wall_s"),
            "exec_wall_s": res.get("exec_wall_s"),
            "attempts_history": res.get("attempts_history") or [],
            "quota_waits": res.get("quota_waits") or 0,
            "rate_limit_retries": res.get("rate_limit_retries") or 0,
            "started_at": started_iso,
            "finished_at": util.utc_now_iso(),
            "stdout_tail": res.get("stdout_tail"),
            "stderr_tail": res.get("stderr_tail"),
            "judge": monitor.judges.get(tid),
        }
        if ans_rec["status"] == "ok":
            jvalid = monitor._j_valid(tid)
            jpass = monitor.judges.get(tid) if jvalid else None
            ans_rec["metrics_result"] = metrics_det.score_response(
                lvl, item, resp_text, operational={"tokens": tok, "tokens_output": tok.get("output")},
                judge_score=jpass, skill_corpus=monitor.skill_corpus, catalog=catalog,
            )
        else:
            ans_rec["metrics_result"] = None
        monitor.save_answer(tid, ans_rec)
        if ans_rec["status"] == "ok" and not monitor._j_valid(tid) and not stop_event.is_set():
            judge_worker.submit(tid)
        log(
            "[FIN] %s status=%s wall=%.1fs resp_chars=%d skills=%s" % (
                tid, ans_rec["status"], time.time() - t0, len(resp_text), ",".join(ans_rec["skills_loaded"]),
            )
        )

    if tasks_to_run:
        workers = max(1, int(concurrency))
        with ThreadPoolExecutor(max_workers=workers, thread_name_prefix="oc-task") as pool:
            futs = [pool.submit(run_task, t) for t in tasks_to_run]
            for f in futs:
                f.result()


def _print_analysis_brief(res: Dict[str, Any]) -> None:
    counts = res.get("counts") or {}
    print("")
    print("=== RESUMEN DE LA CORRIDA ===")
    print("Respuestas OK: %d/%d · Juicios válidos: %d" % (
        counts.get("n_responses_ok", 0), counts.get("n_tasks_planned", 0), counts.get("n_judgments_valid", 0)
    ))
    summary = res.get("summary") or {}
    for mid in levels.GENERIC_METRICS:
        s_s = (summary.get(mid) or {}).get("arm:skills") or {}
        s_n = (summary.get(mid) or {}).get("arm:no_skills") or {}
        pb = ((res.get("paired") or {}).get(mid) or {}).get("both") or {}
        print("  %-32s | skills value=%s c=%s | no_skills value=%s c=%s | p_wilcoxon=%s (Holm=%s)" % (
            mid,
            _f(s_s.get("mean")), _f(s_s.get("coincide_rate")),
            _f(s_n.get("mean")), _f(s_n.get("coincide_rate")),
            _f(pb.get("p_wilcoxon")), _f(pb.get("p_wilcoxon_holm")),
        ))
    paths = res.get("paths") or {}
    print("RESUMEN_METRICAS.md : %s" % paths.get("resumen"))
    print("Resúmenes por métrica: %s" % paths.get("metric_summaries_dir"))
    print("Informe HTML        : %s" % paths.get("report_html"))


def _f(v: Any) -> str:
    if v is None:
        return "—"
    if isinstance(v, float):
        return "%.4f" % v
    return str(v)


def _resolve_judge_config(args: argparse.Namespace, manifest: Optional[Dict[str, Any]] = None) -> Tuple[str, str, str, str, float]:
    manifest = manifest or {}
    mock = bool(getattr(args, "mock", False)) or bool(manifest.get("mock"))
    backend = getattr(args, "judge_backend", None) or (("mock") if mock else None) or manifest.get("judge_backend") or judge.DEFAULT_JUDGE_BACKEND
    if mock:
        backend = "mock"
    model_eff = analyze.effective_judge_model(backend, getattr(args, "judge_model", None) or manifest.get("judge_model"))
    model_pass = model_eff
    if backend == "ollama" and not getattr(args, "judge_model", None) and not manifest.get("judge_model"):
        model_eff = judge.DEFAULT_JUDGE_MODEL
        model_pass = model_eff
    ollama_url = getattr(args, "judge_ollama_url", None) or manifest.get("judge_ollama_url") or judge.DEFAULT_OLLAMA_URL
    timeout_s = float(getattr(args, "judge_timeout_s", None) or manifest.get("judge_timeout_s") or 600.0)
    return backend, model_eff, model_pass, ollama_url, timeout_s


def _expand_item_ids_arg(raw_csv: Optional[str], levels_list: Sequence[str], all_items: Sequence[Dict[str, Any]]) -> List[str]:
    if not raw_csv:
        return []
    toks = [s.strip() for s in str(raw_csv).split(",") if s.strip()]
    out: List[str] = []
    by_id = {it["id"]: it for it in all_items}
    by_stem = {Path(it.get("path", "")).stem.lower(): it["id"] for it in all_items if it.get("path")}
    for tok in toks:
        tu = tok.upper()
        matched: List[str] = []
        for pref in ("L5", "L4"):
            if tu.startswith(pref):
                suffix = tu[len(pref):].lstrip("_-")
                digits = suffix.split("-")[0]
                if digits.isdigit():
                    cand = "%s_%02d" % (pref, int(digits))
                    if cand in by_id and by_id[cand]["level"] in levels_list:
                        matched.append(cand)
                break
        if not matched and tu.isdigit():
            for lvl in levels_list:
                cand = "%s_%02d" % (lvl, int(tu))
                if cand in by_id:
                    matched.append(cand)
        if not matched:
            low = tok.lower()
            if low in by_stem and by_stem[low] not in matched:
                matched.append(by_stem[low])
        for m in matched:
            if m not in out:
                out.append(m)
    return out


def _select_task_ids(
    manifest: Dict[str, Any],
    level_filter: Optional[str],
    item_ids_csv: Optional[str],
    only_task_ids_csv: Optional[str],
    items_by_id: Dict[str, Dict[str, Any]],
) -> Optional[List[str]]:
    sel: Optional[List[str]] = None
    if only_task_ids_csv:
        sel = set(s.strip() for s in only_task_ids_csv.split(",") if s.strip())
    if level_filter in ("L5", "L4"):
        lvl_set = set(t["task_id"] for t in manifest.get("tasks", []) if t["level"] == level_filter)
        sel = lvl_set if sel is None else (sel & lvl_set)
    if item_ids_csv:
        levels_pool = [level_filter] if level_filter in ("L5", "L4") else ["L5", "L4"]
        want_iids = set(_expand_item_ids_arg(item_ids_csv, levels_pool, list(items_by_id.values())))
        iid_set = set(t["task_id"] for t in manifest.get("tasks", []) if t["item_id"] in want_iids)
        sel = iid_set if sel is None else (sel & iid_set)
    if sel is None:
        return None
    return [t["task_id"] for t in manifest.get("tasks", []) if t["task_id"] in sel]


def _default_run_name() -> str:
    return "run_" + time.strftime("%Y_%m_%d__%H_%M_%S")


def _new_run_dir(arg_run_dir: Optional[str]) -> Path:
    runs_root = PROJECT_ROOT / "runs"
    runs_root.mkdir(parents=True, exist_ok=True)
    if arg_run_dir:
        rd = Path(arg_run_dir).resolve()
        if (rd / "manifest.json").is_file():
            raise FileExistsError("Ya existe manifest.json en %s. Usa `resume` para continuarla o elige otro --run-dir." % rd)
        rd.mkdir(parents=True, exist_ok=True)
    else:
        stamp = _default_run_name()
        rd = (runs_root / stamp).resolve()
        suffix = 1
        while rd.exists():
            rd = (runs_root / ("%s_%02d" % (stamp, suffix))).resolve()
            suffix += 1
        rd.mkdir(parents=True, exist_ok=True)
    util.write_text_atomic(runs_root / "LATEST.txt", str(rd) + "\n")
    return rd


def _prepare_new_run(args: argparse.Namespace, log: RunLogger) -> Tuple[Path, Dict[str, Any], Dict[str, Dict[str, Any]], Dict[str, str]]:
    run_dir = _new_run_dir(args.run_dir)
    level_arg = args.level or "both"
    levels_list = ["L5", "L4"] if level_arg == "both" else [level_arg]

    all_for_val = items_mod.load_items(level=level_arg)
    if args.item_ids:
        expanded_ids = _expand_item_ids_arg(args.item_ids, levels_list, all_for_val)
        loaded = [it for it in all_for_val if it["id"] in set(expanded_ids)]
        verrors, vwarns = items_mod.validate_items(loaded, check_distribution=False, level="both")
    else:
        loaded = all_for_val
        verrors, vwarns = items_mod.validate_items(loaded, check_distribution=True, level=level_arg)
    for w in vwarns:
        log("[WARN ITEMS] %s" % w)
    if verrors:
        raise RuntimeError("Errores de validación de ítems: %s" % "; ".join(verrors[:10]))

    loaded.sort(key=lambda it: (0 if it["level"] == "L5" else 1, it["id"]))
    items_by_id = {it["id"]: it for it in loaded}
    prompts_by_item = {it["id"]: items_mod.build_full_prompt(it["level"], it) for it in loaded}

    skills_dict, sk_errs, sk_warns = skills_repo.validate_all_skills()
    for w in sk_warns:
        log("[WARN SKILLS] %s" % w)
    if sk_errs:
        raise RuntimeError("Errores en skills: %s" % "; ".join(sk_errs[:5]))
    skills_repo.snapshot_skills(run_dir, "L5", skills_dict)
    snap_man_p = run_dir / "skills_snapshot" / "manifest.json"
    snap_man = util.read_json(snap_man_p)
    snap_man["level"] = level_arg
    snap_man["target_group"] = "both" if level_arg == "both" else levels.SKILL_GROUP_BY_LEVEL[level_arg]
    util.write_json_atomic(snap_man_p, snap_man)

    raw_tasks: List[Dict[str, Any]] = []
    for rep in range(1, int(args.repetitions) + 1):
        for it in loaded:
            for cond in CONDITIONS:
                tid = "%s_%s_r%02d" % (it["id"], cond, rep)
                raw_tasks.append({
                    "task_id": tid,
                    "item_id": it["id"],
                    "level": it["level"],
                    "condition": cond,
                    "rep": rep,
                    "prompt_sha256": util.sha256_text(prompts_by_item[it["id"]]),
                })
    rng = random.Random(int(args.seed))
    rng.shuffle(raw_tasks)
    if args.only_task_ids:
        only_set = set(s.strip() for s in args.only_task_ids.split(",") if s.strip())
        raw_tasks = [t for t in raw_tasks if t["task_id"] in only_set]

    jb, jm_eff, _jm_pass, jurl, jtimeout = _resolve_judge_config(args)
    model = args.model or DEFAULT_MODEL
    temperature = float(args.temperature if args.temperature is not None else 0.2)
    max_steps = int(args.max_steps if args.max_steps is not None else 6)
    catalog = metrics_det.load_catalog()

    manifest = {
        "experiment_version": __version__,
        "schema_version": "2.0.0",
        "created_at": util.utc_now_iso(),
        "run_id": run_dir.name,
        "run_dir": str(run_dir),
        "level": level_arg,
        "levels": levels_list,
        "conditions": list(CONDITIONS),
        "repetitions": int(args.repetitions),
        "model": model,
        "temperature": temperature,
        "max_steps": max_steps,
        "mock": bool(args.mock),
        "judge_backend": jb,
        "judge_model": jm_eff,
        "judge_ollama_url": jurl,
        "judge_timeout_s": jtimeout,
        "prompt_template_version": levels.PROMPT_TEMPLATE_VERSION,
        "judge_prompt_version": levels.JUDGE_PROMPT_VERSION,
        "metrics_det_version": levels.METRICS_DET_VERSION,
        "catalog_version": catalog.get("version"),
        "skills_fingerprint": skills_repo.skills_fingerprint(skills_dict, None),
        "seed": int(args.seed),
        "accumulated_elapsed_s": 0.0,
        "tasks": raw_tasks,
    }
    util.write_json_atomic(run_dir / "manifest.json", manifest)
    util.write_json_atomic(run_dir / "prompts_snapshot.json", {
        "version": "2.0.0",
        "created_at": util.utc_now_iso(),
        "prompt_template_version": levels.PROMPT_TEMPLATE_VERSION,
        "stage_prefix_common": levels.STAGE_PREFIX_COMMON,
        "items": items_by_id,
        "prompts": prompts_by_item,
    })
    return run_dir, manifest, items_by_id, prompts_by_item


def _load_existing_run(args: argparse.Namespace, mode: str, log: RunLogger) -> Tuple[Path, Dict[str, Any], Dict[str, Dict[str, Any]], Dict[str, str]]:
    run_dir = analyze.resolve_run_dir(getattr(args, "run_dir", None))
    manifest = util.read_json(run_dir / "manifest.json")
    snap_path = run_dir / "prompts_snapshot.json"
    items_by_id: Dict[str, Dict[str, Any]] = {}
    prompts_by_item: Dict[str, str] = {}
    if snap_path.is_file():
        snap = util.read_json(snap_path)
        items_by_id = dict(snap.get("items") or {})
        prompts_by_item = dict(snap.get("prompts") or {})

    missing_items = [t["item_id"] for t in manifest.get("tasks", []) if t["item_id"] not in items_by_id]
    if missing_items:
        for it in items_mod.load_items(level="both"):
            if it["id"] in missing_items:
                items_by_id[it["id"]] = it
        for iid, it in items_by_id.items():
            prompts_by_item.setdefault(iid, items_mod.build_full_prompt(it["level"], it))
        util.write_json_atomic(run_dir / "prompts_snapshot.json", {
            "version": "2.0.0",
            "updated_at": util.utc_now_iso(),
            "items": items_by_id,
            "prompts": prompts_by_item,
        })

    if mode in ("resume", "judge"):
        if not (run_dir / "skills_snapshot" / "manifest.json").is_file():
            skills_dict, sk_errs, _sk_warns = skills_repo.validate_all_skills()
            if sk_errs:
                raise RuntimeError("Skills inválidas al preparar snapshot: %s" % "; ".join(sk_errs))
            skills_repo.snapshot_skills(run_dir, "L5", skills_dict)

    if getattr(args, "model", None):
        manifest["model"] = args.model
    if getattr(args, "temperature", None) is not None:
        manifest["temperature"] = args.temperature
    if getattr(args, "max_steps", None) is not None:
        manifest["max_steps"] = args.max_steps
    jb, jm_eff, _jm_pass, jurl, jtimeout = _resolve_judge_config(args, manifest)
    manifest["judge_backend"] = jb
    manifest["judge_model"] = jm_eff
    manifest["judge_ollama_url"] = jurl
    manifest["judge_timeout_s"] = jtimeout
    if mode != "analyze":
        util.write_json_atomic(run_dir / "manifest.json", manifest)
    return run_dir, manifest, items_by_id, prompts_by_item


def _execute_common(args: argparse.Namespace, mode: str) -> int:
    rd_for_log = analyze.resolve_run_dir(getattr(args, "run_dir", None)) if mode != "run" else (
        Path(args.run_dir).resolve() if args.run_dir else None
    )
    log = RunLogger((rd_for_log / "runner.log") if rd_for_log is not None else None)

    if mode == "run":
        run_dir, manifest, items_by_id, prompts_by_item = _prepare_new_run(args, log)
        log = RunLogger(run_dir / "runner.log")
        log("Nueva corrida creada en %s (mock=%s, nivel=%s, tareas=%d)" % (
            run_dir, manifest.get("mock"), manifest.get("level"), len(manifest.get("tasks", []))
        ))
    else:
        run_dir, manifest, items_by_id, prompts_by_item = _load_existing_run(args, mode, log)
        log = RunLogger(run_dir / "runner.log")
        log("%s sobre corrida existente en %s (tareas en manifest=%d)" % (mode, run_dir, len(manifest.get("tasks", []))))

    model = args.model or manifest.get("model") or DEFAULT_MODEL
    temperature = float(args.temperature if args.temperature is not None else (manifest.get("temperature") if manifest.get("temperature") is not None else 0.2))
    max_steps = int(args.max_steps if args.max_steps is not None else (manifest.get("max_steps") or 6))
    mock = bool(args.mock or manifest.get("mock"))
    manifest["mock"] = mock

    jb, jm_eff, jm_pass, jurl, jtimeout = _resolve_judge_config(args, manifest)
    manifest["judge_backend"] = jb
    manifest["judge_model"] = jm_eff
    util.write_json_atomic(run_dir / "manifest.json", manifest)

    snap_skills_for_corpus = skills_repo.load_snapshot_skills(run_dir, "L5")
    skill_corpus = metrics_det.skill_corpus_from_snapshot(snap_skills_for_corpus)

    stop_event = threading.Event()
    monitor = LiveMonitor(
        run_dir=run_dir,
        manifest=manifest,
        items_by_id=items_by_id,
        skill_corpus=skill_corpus,
        judge_backend=jb,
        judge_model_eff=jm_eff,
        log_fn=log,
        judge_queue_size_fn=None,
    )
    judge_worker: Optional[JudgeWorker] = None
    if jb in ("ollama", "mock", "gemini"):
        judge_worker = JudgeWorker(
            monitor=monitor,
            judge_backend=jb,
            judge_model_pass=jm_pass,
            judge_ollama_url=jurl,
            judge_timeout_s=jtimeout,
            log_fn=log,
            stop_event=stop_event,
        )
        monitor.judge_queue_size_fn = lambda: judge_worker.queue_size() if judge_worker is not None else 0
        judge_worker.start()

    exit_code = 0
    try:
        if mode in ("run", "resume"):
            lvl_sel = args.level if (mode == "resume" and args.level in ("L5", "L4")) else None
            sel_tids = _select_task_ids(manifest, lvl_sel, args.item_ids, args.only_task_ids, items_by_id)
            monitor.write_snapshot("running_opencode")
            _run_opencode_phase(
                run_dir=run_dir,
                manifest=manifest,
                monitor=monitor,
                prompts_by_item=prompts_by_item,
                model=model,
                temperature=temperature,
                max_steps=max_steps,
                mock=mock,
                concurrency=max(1, int(args.concurrency)),
                timeout_s=float(args.timeout_s),
                max_retries=int(args.max_retries),
                max_rate_retries=int(args.max_rate_retries),
                wait_for_quota=not bool(args.no_wait_quota),
                quota_wait_minutes=float(args.quota_wait_minutes),
                max_quota_waits=int(args.max_quota_waits),
                seed=int(args.seed if args.seed is not None else (manifest.get("seed") or 42)),
                judge_worker=judge_worker,
                stop_event=stop_event,
                log=log,
                selected_task_ids=sel_tids,
                force_run=bool(getattr(args, "force", False) and mode == "resume"),
            )
            monitor.write_snapshot("waiting_judgments")
            if judge_worker is not None:
                judge_worker.finish()
            judge_worker = None
        elif mode == "judge":
            sel_tids = _select_task_ids(manifest, args.level, args.item_ids, args.only_task_ids, items_by_id)
            sel_set = set(sel_tids) if sel_tids is not None else None
            monitor.write_snapshot("judging")
            if judge_worker is not None:
                for t in manifest["tasks"]:
                    tid = t["task_id"]
                    if sel_set is not None and tid not in sel_set:
                        continue
                    ans = monitor.answers.get(tid) or {}
                    if ans.get("status") != "ok" or not str(ans.get("response_text") or "").strip():
                        continue
                    if not bool(getattr(args, "force", False)) and monitor._j_valid(tid):
                        continue
                    judge_worker.submit(tid)
                judge_worker.finish()
                judge_worker = None
    except KeyboardInterrupt:
        log("Interrupción de usuario (Ctrl+C): deteniendo nuevas llamadas y guardando análisis parcial...")
        stop_event.set()
        exit_code = 130
    finally:
        if judge_worker is not None:
            if stop_event.is_set():
                judge_worker.abort_pending()
            judge_worker.finish(timeout=30.0)
        manifest["accumulated_elapsed_s"] = monitor.elapsed_s()
        util.write_json_atomic(run_dir / "manifest.json", manifest)
        monitor.write_snapshot("analyzing")

    res = analyze.analyze_run(run_dir, seed=int(args.seed or 0))
    monitor.write_snapshot("completed" if exit_code == 0 else "interrupted")
    _print_analysis_brief(res)
    return exit_code


def cmd_doctor(args: argparse.Namespace) -> int:
    checks: List[Tuple[str, bool, str]] = []

    py_ok = sys.version_info >= (3, 8)
    checks.append(("Versión de Python >= 3.8", py_ok, "%d.%d.%d (%s)" % (sys.version_info[0], sys.version_info[1], sys.version_info[2], sys.executable)))

    skills_dict, sk_errs, sk_warns = skills_repo.validate_all_skills()
    checks.append(("8 skills válidas en .opencode/skills/<grupo>/<skill>", len(skills_dict) == 8 and not sk_errs, "skills=%d errores=%s warnings=%d" % (len(skills_dict), sk_errs[:2], len(sk_warns))))

    try:
        l5_items = items_mod.load_items(level="L5")
        l4_items = items_mod.load_items(level="L4")
        e5, w5 = items_mod.validate_items(l5_items, check_distribution=True, level="L5")
        e4, w4 = items_mod.validate_items(l4_items, check_distribution=True, level="L4")
        items_ok = (len(l5_items) == 10 and len(l4_items) == 10 and not e5 and not e4)
        checks.append(("20 ítems en user_interaction/<grupo> (10 L5 + 10 L4, validación completa)", items_ok, "L5=%d (err=%d) L4=%d (err=%d) warns=%d/%d" % (len(l5_items), len(e5), len(l4_items), len(e4), len(w5), len(w4))))
    except Exception as exc:
        checks.append(("20 ítems en user_interaction/<grupo>", False, str(exc)))

    cat_res = metrics_det.validate_catalog()
    ver_res = metrics_det.verify_metrics()
    checks.append(("Catálogo y 6 métricas genéricas verificadas", bool(cat_res.get("ok")) and bool(ver_res.get("ok")), "catalog_ok=%s verify=%d/%d" % (cat_res.get("ok"), ver_res.get("passed_checks"), ver_res.get("total_checks"))))

    exe = config_builder.find_opencode_exe()
    oc_ver = config_builder.get_opencode_version(exe) if exe else None
    checks.append(("Ejecutable OpenCode (.exe) disponible y ejecutable", bool(exe and oc_ver), "exe=%s version=%s" % (exe, oc_ver)))

    jm = args.judge_model or judge.DEFAULT_JUDGE_MODEL
    jurl = args.judge_ollama_url or judge.DEFAULT_OLLAMA_URL
    ollama_ok = False
    ollama_detail = ""
    try:
        with urllib.request.urlopen(jurl.rstrip("/") + "/api/tags", timeout=8.0) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        names = [str(m.get("name") or "") for m in (data.get("models") or []) if isinstance(m, dict)]
        ollama_ok = any(n == jm or n.startswith(jm + ":") or (":" not in jm and n.startswith(jm)) for n in names)
        ollama_detail = "modelos=%s (requerido %s)" % (", ".join(names), jm)
    except Exception as exc:
        ollama_detail = "No se pudo contactar con %s: %s" % (jurl, exc)
    checks.append(("Ollama accesible con modelo juez", ollama_ok, ollama_detail))

    print("=== DOCTOR DEL EXPERIMENTO ===")
    all_ok = True
    for name, ok, detail in checks:
        print("%s %s — %s" % ("[OK]" if ok else "[FAIL]", name, detail))
        if not ok:
            all_ok = False
    return 0 if all_ok else 1


def cmd_verify_metrics(_args: argparse.Namespace) -> int:
    report, path = metrics_det.write_verification_report()
    print("verify_metrics: %d/%d checks OK (ok=%s)" % (report.get("passed_checks"), report.get("total_checks"), report.get("ok")))
    print("Informe escrito en: %s" % path)
    return 0 if report.get("ok") else 1


def cmd_analyze_only(args: argparse.Namespace) -> int:
    rd = analyze.resolve_run_dir(getattr(args, "run_dir", None))
    res = analyze.analyze_run(rd, seed=int(args.seed or 0))
    _print_analysis_brief(res)
    return 0


def cmd_smoke(args: argparse.Namespace) -> int:
    # Smoke E2E: 1 item por nivel por defecto, ambos brazos, 1 repetición.
    if not args.item_ids:
        args.item_ids = "L5_01,L4_01"
    if not args.repetitions:
        args.repetitions = 1
    if not args.concurrency:
        args.concurrency = 2
    if not getattr(args, "run_dir", None):
        runs_root = PROJECT_ROOT / "runs"
        runs_root.mkdir(parents=True, exist_ok=True)
        args.run_dir = str((runs_root / _default_run_name()).resolve())
    return _execute_common(args, "run")


def _add_exec_options(p: argparse.ArgumentParser, default_level: Optional[str]) -> None:
    p.add_argument("--level", choices=["L5", "L4", "both"], default=default_level)
    p.add_argument("--repetitions", "--reps", dest="repetitions", type=int, default=1)
    p.add_argument("--concurrency", type=int, default=3)
    p.add_argument("--model", default=None)
    p.add_argument("--temperature", type=float, default=None)
    p.add_argument("--max-steps", dest="max_steps", type=int, default=None)
    p.add_argument("--judge-backend", choices=["ollama", "mock", "gemini"], default=None)
    p.add_argument("--judge-model", default=None)
    p.add_argument("--judge-ollama-url", default=None)
    p.add_argument("--judge-timeout-s", type=float, default=None)
    p.add_argument("--run-dir", default=None)
    p.add_argument("--item-ids", default=None, help="IDs separados por comas, ej. L5_01,L4_03")
    p.add_argument("--only-task-ids", default=None, help="task_id exactos separados por comas")
    p.add_argument("--mock", action="store_true", default=False)
    p.add_argument("--timeout-s", type=float, default=900.0)
    p.add_argument("--max-retries", type=int, default=4)
    p.add_argument("--max-rate-retries", type=int, default=20)
    p.add_argument("--quota-wait-minutes", type=float, default=10.0)
    p.add_argument("--no-wait-quota", action="store_true", default=False)
    p.add_argument("--max-quota-waits", type=int, default=0, help="0 = esperas de cuota ilimitadas")
    p.add_argument("--seed", type=int, default=42)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Runner del experimento de skills por nivel de abstracción (L5/L4)")
    sub = parser.add_subparsers(dest="command", required=True)

    p_run = sub.add_parser("run", help="Crear y ejecutar una corrida nueva")
    _add_exec_options(p_run, "both")
    p_run.set_defaults(func=lambda a: _execute_common(a, "run"))

    p_resume = sub.add_parser("resume", help="Reanudar tareas pendientes o fallidas y juzgar lo pendiente")
    _add_exec_options(p_resume, None)
    p_resume.add_argument("--force", action="store_true", default=False, help="Reejecutar también tareas con respuesta OK")
    p_resume.set_defaults(func=lambda a: _execute_common(a, "resume"))

    p_judge = sub.add_parser("judge", help="Rejuzgar respuestas sin juicio válido (o todas con --force)")
    _add_exec_options(p_judge, None)
    p_judge.add_argument("--force", action="store_true", default=False, help="Forzar rejuzgado de todas las respuestas OK")
    p_judge.set_defaults(func=lambda a: _execute_common(a, "judge"))

    p_an = sub.add_parser("analyze", help="Recalcular métricas, tests y resúmenes de una corrida")
    p_an.add_argument("--run-dir", default=None)
    p_an.add_argument("--seed", type=int, default=0)
    p_an.set_defaults(func=cmd_analyze_only)

    p_smoke = sub.add_parser("smoke", help="Smoke test E2E en mock (2 items por defecto) o real")
    _add_exec_options(p_smoke, "both")
    p_smoke.add_argument("--force", action="store_true", default=False)
    p_smoke.set_defaults(_smoke=True, func=cmd_smoke)

    p_doc = sub.add_parser("doctor", help="Comprobar entorno, skills, ítems, OpenCode y Ollama")
    p_doc.add_argument("--judge-model", default=None)
    p_doc.add_argument("--judge-ollama-url", default=None)
    p_doc.set_defaults(func=cmd_doctor)

    p_vm = sub.add_parser("verify-metrics", help="Ejecutar batería verify_metrics y regenerar VERIFICACION.md")
    p_vm.set_defaults(func=cmd_verify_metrics)

    return parser


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return int(args.func(args) or 0)


if __name__ == "__main__":
    sys.exit(main())
