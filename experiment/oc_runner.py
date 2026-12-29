from __future__ import annotations

import json
import os
import queue
import random
import signal
import subprocess
import threading
import time
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Sequence, Set, Tuple

from experiment import levels
from experiment import util

DEFAULT_PROTECT_PID = 16676
QUOTA_MARKERS = ("free usage limit reached", "subscribe to opencode go")
RATE_LIMIT_MARKERS = ("429", "too many requests", "rate limit", "rate_limit")


def _powershell_process_snapshot() -> List[Dict[str, int]]:
    flags = getattr(subprocess, "CREATE_NO_WINDOW", 0) if os.name == "nt" else 0
    cmd = [
        "powershell",
        "-NoProfile",
        "-NonInteractive",
        "-Command",
        "Get-CimInstance Win32_Process | Select-Object ProcessId,ParentProcessId | ConvertTo-Json -Compress",
    ]
    proc = subprocess.run(
        cmd,
        stdout=subprocess.PIPE,
        stderr=subprocess.DEVNULL,
        timeout=20,
        creationflags=flags,
    )
    raw = proc.stdout.decode("utf-8", "replace").strip()
    if not raw:
        return []
    data = json.loads(raw)
    if isinstance(data, dict):
        data = [data]
    out = []
    for d in data:
        try:
            out.append({"pid": int(d["ProcessId"]), "ppid": int(d["ParentProcessId"] or 0)})
        except Exception:
            continue
    return out


def _protected_pids(snap: Sequence[Dict[str, int]], extra_protect: Sequence[int] = ()) -> Set[int]:
    parent_map = {r["pid"]: r["ppid"] for r in snap}
    prot: Set[int] = {os.getpid(), os.getppid(), DEFAULT_PROTECT_PID}
    prot.update(int(p) for p in extra_protect)
    cur = os.getpid()
    seen = set()
    while cur and cur not in seen:
        seen.add(cur)
        prot.add(cur)
        cur = parent_map.get(cur, 0)
    return prot


def kill_process_tree(root_pid: int, extra_protect: Sequence[int] = ()) -> List[int]:
    root_pid = int(root_pid)
    if root_pid <= 0:
        return []
    try:
        snap = _powershell_process_snapshot() if os.name == "nt" else []
    except Exception:
        snap = []
    prot = _protected_pids(snap, extra_protect)
    if root_pid in prot:
        return []

    if os.name == "nt":
        flags = getattr(subprocess, "CREATE_NO_WINDOW", 0)
        children: Dict[int, List[int]] = {}
        for r in snap:
            children.setdefault(r["ppid"], []).append(r["pid"])
        order: List[int] = []
        stack = [root_pid]
        visited: Set[int] = set()
        while stack:
            cur = stack.pop()
            if cur in visited or cur in prot:
                continue
            visited.add(cur)
            order.append(cur)
            for ch in children.get(cur, []):
                stack.append(ch)
        killed: List[int] = []
        if root_pid not in prot:
            subprocess.run(
                ["taskkill", "/PID", str(root_pid), "/T", "/F"],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                timeout=15,
                creationflags=flags,
            )
        for pid in reversed(order):
            if pid in prot:
                continue
            try:
                res = subprocess.run(
                    ["taskkill", "/PID", str(pid), "/F"],
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                    timeout=10,
                    creationflags=flags,
                )
                if res.returncode == 0:
                    killed.append(pid)
            except Exception:
                continue
        return sorted(set(killed + [root_pid]))

    killed = []
    try:
        os.killpg(root_pid, signal.SIGKILL)
        killed.append(root_pid)
    except Exception:
        pass
    if root_pid not in prot:
        try:
            os.kill(root_pid, signal.SIGKILL)
            killed.append(root_pid)
        except Exception:
            pass
    return killed


def detect_quota_text(text: str) -> bool:
    low = text.lower()
    return any(m in low for m in QUOTA_MARKERS)


def detect_rate_limit_text(text: str) -> bool:
    low = text.lower()
    if "429" in low and ("error" in low or "status" in low or "api" in low or "limit" in low):
        return True
    return ("too many requests" in low) or ("rate limit exceeded" in low)


def parse_opencode_jsonl(text: str, level: str) -> Dict[str, Any]:
    text_events: List[Tuple[int, str]] = []
    skills_loaded: List[str] = []
    skill_invocations = 0
    skill_attempts = 0
    tool_calls: Dict[str, int] = {}
    tokens = {"input": 0, "output": 0, "reasoning": 0, "total": 0, "cache_read": 0, "cache_write": 0}
    cost = 0.0
    steps = 0
    session_id: Optional[str] = None
    last_tool_event_idx = -1
    unparsed_lines = 0
    error_messages: List[str] = []
    event_idx = 0

    for line in text.splitlines():
        line = line.strip()
        if not line:
            continue
        if not line.startswith("{"):
            unparsed_lines += 1
            continue
        try:
            ev = json.loads(line)
        except Exception:
            unparsed_lines += 1
            continue
        if not isinstance(ev, dict):
            continue
        etype = ev.get("type")
        part = ev.get("part") if isinstance(ev.get("part"), dict) else {}
        sid = ev.get("sessionID") or part.get("sessionID")
        if isinstance(sid, str) and sid:
            session_id = sid

        if etype == "text" and isinstance(part.get("text"), str):
            t = part["text"]
            if t.strip():
                text_events.append((event_idx, t))
        elif etype == "tool_use" or part.get("type") == "tool":
            tname = str(part.get("tool") or "unknown")
            tool_calls[tname] = tool_calls.get(tname, 0) + 1
            last_tool_event_idx = event_idx
            if tname == "skill":
                skill_attempts += 1
                state = part.get("state") if isinstance(part.get("state"), dict) else {}
                st_status = state.get("status")
                inp = state.get("input") if isinstance(state.get("input"), dict) else {}
                sname = inp.get("name") or state.get("input") if isinstance(state.get("input"), str) else inp.get("name")
                if st_status == "completed":
                    skill_invocations += 1
                    if isinstance(sname, str) and sname and sname not in skills_loaded:
                        skills_loaded.append(sname)
        elif etype == "step_finish" or part.get("type") == "step-finish":
            steps += 1
            tk = part.get("tokens") if isinstance(part.get("tokens"), dict) else {}
            ti = int(tk.get("input") or 0)
            to = int(tk.get("output") or 0)
            tr = int(tk.get("reasoning") or 0)
            tt = int(tk.get("total") or (ti + to + tr))
            tokens["input"] += ti
            tokens["output"] += to
            tokens["reasoning"] += tr
            tokens["total"] += tt
            cache = tk.get("cache") if isinstance(tk.get("cache"), dict) else {}
            tokens["cache_read"] += int(cache.get("read") or 0)
            tokens["cache_write"] += int(cache.get("write") or 0)
            try:
                cost += float(part.get("cost") or 0.0)
            except Exception:
                pass
        elif etype == "error":
            err = ev.get("error")
            if isinstance(err, dict):
                msg = err.get("message") or json.dumps(err, ensure_ascii=False)[:500]
            else:
                msg = str(err or "unknown error")
            error_messages.append(str(msg))
            if detect_quota_text(str(msg)) or detect_quota_text(line):
                pass

    post_tool_texts = [t for (idx, t) in text_events if idx > last_tool_event_idx]
    all_text = "\n\n".join(t for (_, t) in text_events).strip()
    response_text = ("\n\n".join(post_tool_texts).strip() if post_tool_texts else all_text)
    level_skills = set(levels.SKILLS_BY_LEVEL.get(level, []))
    skill_invoked = any(s in level_skills for s in skills_loaded)

    return {
        "response_text": response_text,
        "all_text": all_text,
        "skills_loaded": skills_loaded,
        "skills_loaded_count": len(skills_loaded),
        "skill_invocations": skill_invocations,
        "skill_attempts": skill_attempts,
        "skill_invoked": skill_invoked,
        "any_skill_invoked": len(skills_loaded) > 0,
        "tool_calls": tool_calls,
        "tokens": tokens,
        "cost": cost,
        "steps": steps,
        "session_id": session_id,
        "unparsed_lines": unparsed_lines,
        "event_errors": error_messages,
        "off_level_skills_loaded": [s for s in skills_loaded if s not in level_skills],
    }


def _reader_thread(pipe: Any, q: "queue.Queue[Optional[bytes]]") -> None:
    try:
        while True:
            try:
                chunk = pipe.read(65536)
            except AttributeError:
                chunk = pipe.read1(65536)
            if not chunk:
                break
            q.put(chunk)
    except Exception:
        pass
    finally:
        q.put(None)


def run_once(
    cmd: Sequence[str],
    sandbox: Path,
    env: Dict[str, str],
    timeout_s: float,
    level: str,
    raw_jsonl_path: Path,
    stderr_log_path: Path,
    quota_fail_fast_s: float = 10.0,
) -> Dict[str, Any]:
    Path(raw_jsonl_path).parent.mkdir(parents=True, exist_ok=True)
    Path(stderr_log_path).parent.mkdir(parents=True, exist_ok=True)
    flags = getattr(subprocess, "CREATE_NO_WINDOW", 0) if os.name == "nt" else 0
    start = time.monotonic()
    deadline = start + timeout_s
    out_q: "queue.Queue[Optional[bytes]]" = queue.Queue()
    err_q: "queue.Queue[Optional[bytes]]" = queue.Queue()
    out_chunks: List[bytes] = []
    err_chunks: List[bytes] = []
    proc: Optional[subprocess.Popen] = None

    result_meta: Dict[str, Any] = {
        "status": "error",
        "error_kind": None,
        "returncode": None,
        "timed_out": False,
        "quota_detected": False,
        "rate_limit_detected": False,
        "error_message": None,
    }

    try:
        proc = subprocess.Popen(
            list(cmd),
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            bufsize=0,
            cwd=str(sandbox),
            env=env,
            shell=False,
            creationflags=flags,
        )
    except Exception as exc:
        result_meta["error_kind"] = "launch_error"
        result_meta["error_message"] = str(exc)
        result_meta["wall_s"] = time.monotonic() - start
        result_meta["exec_wall_s"] = result_meta["wall_s"]
        result_meta.update(parse_opencode_jsonl("", level))
        return result_meta

    t_out = threading.Thread(target=_reader_thread, args=(proc.stdout, out_q), daemon=True)
    t_err = threading.Thread(target=_reader_thread, args=(proc.stderr, err_q), daemon=True)
    t_out.start()
    t_err.start()

    out_done = False
    err_done = False
    quota_first_seen: Optional[float] = None
    recent_text = ""
    killed_for_quota = False
    killed_for_timeout = False
    last_poll = time.monotonic()

    while True:
        now = time.monotonic()
        try:
            while True:
                chunk = out_q.get_nowait()
                if chunk is None:
                    out_done = True
                    break
                out_chunks.append(chunk)
                recent_text = (recent_text + chunk.decode("utf-8", "replace"))[-8192:]
        except queue.Empty:
            pass
        try:
            while True:
                chunk = err_q.get_nowait()
                if chunk is None:
                    err_done = True
                    break
                err_chunks.append(chunk)
                recent_text = (recent_text + chunk.decode("utf-8", "replace"))[-8192:]
        except queue.Empty:
            pass

        if detect_quota_text(recent_text) and not result_meta["quota_detected"]:
            result_meta["quota_detected"] = True
            quota_first_seen = now
        if result_meta["quota_detected"] and not killed_for_quota and quota_first_seen is not None:
            if (now - quota_first_seen) >= quota_fail_fast_s:
                if proc.poll() is None:
                    kill_process_tree(proc.pid)
                    killed_for_quota = True

        if now >= deadline and not killed_for_timeout:
            result_meta["timed_out"] = True
            killed_for_timeout = True
            kill_process_tree(proc.pid)

        if proc.poll() is not None and out_done and err_done:
            break
        if killed_for_timeout or killed_for_quota:
            if now - last_poll > 5.0:
                kill_process_tree(proc.pid)
                last_poll = now
            if proc.poll() is not None:
                drain_until = time.monotonic() + 1.5
                while time.monotonic() < drain_until and not (out_done and err_done):
                    try:
                        c = out_q.get(timeout=0.05)
                        if c is None:
                            out_done = True
                        else:
                            out_chunks.append(c)
                    except queue.Empty:
                        pass
                    try:
                        c = err_q.get_nowait()
                        if c is None:
                            err_done = True
                        else:
                            err_chunks.append(c)
                    except queue.Empty:
                        pass
                break
        time.sleep(0.05)

    try:
        rc = proc.wait(timeout=10)
    except Exception:
        kill_process_tree(proc.pid)
        rc = proc.poll()
    result_meta["returncode"] = rc
    wall_s = time.monotonic() - start
    t_out.join(timeout=2.0)
    t_err.join(timeout=2.0)
    for pipe in (proc.stdout, proc.stderr):
        try:
            if pipe:
                pipe.close()
        except Exception:
            pass

    out_bytes = b"".join(out_chunks)
    err_bytes = b"".join(err_chunks)
    out_text = out_bytes.decode("utf-8", "replace")
    err_text = err_bytes.decode("utf-8", "replace")

    util.write_text_atomic(Path(raw_jsonl_path), out_text)
    util.write_text_atomic(Path(stderr_log_path), err_text)

    parsed = parse_opencode_jsonl(out_text, level)
    parsed["wall_s"] = wall_s
    parsed["exec_wall_s"] = wall_s
    result_meta.update(parsed)
    result_meta["stdout_tail"] = out_text[-4000:]
    result_meta["stderr_tail"] = err_text[-4000:]

    err_combined = (out_text[-8000:] + "\n" + err_text[-8000:]).lower()
    if result_meta["quota_detected"] or detect_quota_text(err_combined):
        result_meta["status"] = "error"
        result_meta["error_kind"] = "quota_exhausted"
        result_meta["error_message"] = "Free usage limit reached / quota exhausted"
    elif result_meta["timed_out"]:
        result_meta["status"] = "error"
        result_meta["error_kind"] = "timeout"
        result_meta["error_message"] = "Timeout after %.1fs" % timeout_s
    elif rc == 0 and result_meta["response_text"].strip():
        result_meta["status"] = "ok"
        result_meta["error_kind"] = None
    elif detect_rate_limit_text(err_combined):
        result_meta["status"] = "error"
        result_meta["error_kind"] = "rate_limited"
        result_meta["error_message"] = "Rate limit / HTTP 429"
    elif rc == 0 and not result_meta["response_text"].strip():
        result_meta["status"] = "error"
        result_meta["error_kind"] = "empty_response"
        result_meta["error_message"] = "Exit code 0 with empty response_text"
    else:
        result_meta["status"] = "error"
        result_meta["error_kind"] = "nonzero_exit"
        tail = result_meta["event_errors"][-1] if result_meta["event_errors"] else result_meta["stderr_tail"][-400:]
        result_meta["error_message"] = "Exit code %s: %s" % (rc, tail)
    return result_meta


def _interruptible_sleep(seconds: float, sleep_fn: Callable[[float], None], stop_check: Optional[Callable[[], bool]] = None) -> bool:
    remaining = max(0.0, float(seconds))
    while remaining > 0:
        if stop_check is not None and stop_check():
            return False
        step = min(5.0, remaining)
        sleep_fn(step)
        remaining -= step
    return not (stop_check is not None and stop_check())


def run_with_retries(
    run_callable: Callable[[int], Dict[str, Any]],
    level: str,
    max_retries: int = 4,
    max_rate_retries: int = 20,
    wait_for_quota: bool = True,
    quota_wait_minutes: float = 10.0,
    max_quota_waits: int = 0,
    base_backoff_s: float = 20.0,
    max_backoff_s: float = 300.0,
    sleep_fn: Callable[[float], None] = time.sleep,
    log_fn: Optional[Callable[[str], None]] = None,
    rng: Optional[random.Random] = None,
    stop_check: Optional[Callable[[], bool]] = None,
    on_attempt_done: Optional[Callable[[Dict[str, Any], int], None]] = None,
) -> Dict[str, Any]:
    rng = rng or random.Random(12345)
    attempts_history: List[Dict[str, Any]] = []
    regular_retries = 0
    rate_retries = 0
    quota_waits = 0
    attempt_no = 0
    last_res: Optional[Dict[str, Any]] = None

    def log(msg: str) -> None:
        if log_fn is not None:
            log_fn(msg)

    while True:
        attempt_no += 1
        res = run_callable(attempt_no)
        last_res = res
        rec = {
            "attempt": attempt_no,
            "status": res.get("status"),
            "error_kind": res.get("error_kind"),
            "wall_s": round(float(res.get("wall_s") or 0.0), 3),
            "returncode": res.get("returncode"),
            "timestamp": util.utc_now_iso(),
            "response_chars": len(res.get("response_text") or ""),
            "error_message": (str(res.get("error_message"))[:300] if res.get("error_message") else None),
        }
        attempts_history.append(rec)
        if on_attempt_done is not None:
            on_attempt_done(res, attempt_no)

        if res.get("status") == "ok":
            out = dict(res)
            out["attempts_history"] = attempts_history
            out["quota_waits"] = quota_waits
            out["rate_limit_retries"] = rate_retries
            return out

        kind = res.get("error_kind")
        if kind == "quota_exhausted":
            quota_waits += 1
            if not wait_for_quota or (max_quota_waits > 0 and quota_waits > max_quota_waits):
                log("Cuota agotada y espera desactivada/agotada (quota_waits=%d); abortando tarea." % quota_waits)
                break
            mult = min(3.0, 1.0 + 0.25 * (quota_waits - 1))
            base_wait = min(30.0 * 60.0, max(1.0, quota_wait_minutes * 60.0) * mult)
            wait_s = base_wait * rng.uniform(0.9, 1.1)
            log("Cuota OpenCode agotada (espera %d). Durmiendo %.1f s antes de reintentar (no consume max_retries)." % (quota_waits, wait_s))
            if not _interruptible_sleep(wait_s, sleep_fn, stop_check):
                res["error_kind"] = "stopped_by_user"
                break
            continue

        if kind == "rate_limited":
            rate_retries += 1
            if max_rate_retries > 0 and rate_retries > max_rate_retries:
                log("Máximo de reintentos por rate-limit alcanzado (%d)." % rate_retries)
                break
            wait_s = min(120.0, 15.0 * (1.6 ** (rate_retries - 1)))
            wait_s += rng.uniform(0.0, 0.2 * wait_s)
            log("Rate limit detectado (reintento %d/%d). Durmiendo %.1f s." % (rate_retries, max_rate_retries, wait_s))
            if not _interruptible_sleep(wait_s, sleep_fn, stop_check):
                res["error_kind"] = "stopped_by_user"
                break
            continue

        regular_retries += 1
        if regular_retries > max_retries:
            log("Agotados los %d reintentos normales (error_kind=%s)." % (max_retries, kind))
            break
        wait_s = min(max_backoff_s, base_backoff_s * (2.0 ** (regular_retries - 1)))
        wait_s += rng.uniform(0.0, 0.2 * wait_s)
        log("Error transitorio %s (reintento %d/%d). Durmiendo %.1f s." % (kind, regular_retries, max_retries, wait_s))
        if not _interruptible_sleep(wait_s, sleep_fn, stop_check):
            if last_res is not None:
                last_res["error_kind"] = "stopped_by_user"
            break

    out = dict(last_res or {"status": "error", "error_kind": "unknown"})
    out["status"] = "error"
    if out.get("error_kind") not in ("quota_exhausted", "stopped_by_user"):
        pass
    out["attempts_history"] = attempts_history
    out["quota_waits"] = quota_waits
    out["rate_limit_retries"] = rate_retries
    return out
