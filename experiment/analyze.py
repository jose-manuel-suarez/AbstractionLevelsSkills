from __future__ import annotations

import csv
import json
import math
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple
from xml.sax.saxutils import escape

from experiment import judge, levels, metrics_det, skills_repo, stats, util

CONDITIONS = ("skills", "no_skills")
CONFUSION_LABELS = ("dominio-arq-hibrida", "algoritmos-patrones", "no_declarado")


def _safe_float(v: Any) -> Optional[float]:
    if v is None or isinstance(v, bool):
        return None
    try:
        f = float(v)
    except Exception:
        return None
    if math.isnan(f):
        return None
    return f


def _fmt(v: Any, digits: int = 4) -> str:
    if v is None:
        return "—"
    if isinstance(v, bool):
        return "1" if v else "0"
    if isinstance(v, int):
        return str(v)
    if isinstance(v, float):
        if math.isnan(v):
            return "—"
        if math.isinf(v):
            return "∞" if v > 0 else "−∞"
        if abs(v) >= 10000:
            return ("{:,.0f}".format(v)).replace(",", " ")
        if v != 0 and abs(v) < 0.0001:
            return "{:.2e}".format(v)
        s = ("{:." + str(digits) + "f}").format(v)
        return s.rstrip("0").rstrip(".") if "." in s else s
    return str(v)


def _json_clean(obj: Any) -> Any:
    if isinstance(obj, float):
        if math.isnan(obj):
            return None
        if math.isinf(obj):
            return "Infinity" if obj > 0 else "-Infinity"
        return obj
    if isinstance(obj, dict):
        return {str(k): _json_clean(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [_json_clean(x) for x in obj]
    return obj


def _csv_write(path: Path, rows: Sequence[Dict[str, Any]], fieldnames: Optional[Sequence[str]] = None) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fields = list(fieldnames) if fieldnames is not None else []
    if fieldnames is None:
        seen = set()
        for r in rows:
            for k in r.keys():
                if k not in seen:
                    seen.add(k)
                    fields.append(k)
    tmp = path.with_name(path.name + ".tmp")
    with open(str(tmp), "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore", lineterminator="\n")
        w.writeheader()
        for r in rows:
            clean = {}
            for k in fields:
                v = r.get(k)
                if isinstance(v, float) and (math.isnan(v) or math.isinf(v)):
                    v = _fmt(v)
                elif isinstance(v, (list, dict)):
                    v = json.dumps(v, ensure_ascii=False)
                clean[k] = v
            w.writerow(clean)
    tmp.replace(path)


def md_table(headers: Sequence[str], rows: Sequence[Sequence[Any]]) -> str:
    out = ["| " + " | ".join(str(h) for h in headers) + " |"]
    out.append("|" + "|".join("---" for _ in headers) + "|")
    for r in rows:
        cells = []
        for c in r:
            s = str(c).replace("|", "\\|").replace("\n", " ")
            cells.append(s)
        out.append("| " + " | ".join(cells) + " |")
    return "\n".join(out)


def resolve_run_dir(arg: Optional[str]) -> Path:
    if arg:
        return Path(arg).resolve()
    latest = Path(__file__).resolve().parent.parent / "runs" / "LATEST.txt"
    if latest.is_file():
        p = Path(util.read_text(latest).strip())
        if p.is_dir():
            return p.resolve()
    runs_root = Path(__file__).resolve().parent.parent / "runs"
    cands = sorted([p for p in runs_root.glob("exp_*") if p.is_dir()], key=lambda p: p.name, reverse=True) if runs_root.is_dir() else []
    if cands:
        return cands[0].resolve()
    raise FileNotFoundError("No se encontró directorio de corrida (indica --run-dir)")


def effective_judge_model(backend: str, model: Optional[str]) -> str:
    if backend == "mock":
        return "mock-judge"
    if model:
        return model
    if backend == "ollama":
        return "gpt-oss:20b"
    if backend == "gemini":
        return "gemini-2.5-flash"
    return model or ""


def _infer_label(inferred: Optional[str]) -> str:
    if inferred in ("dominio-arq-hibrida", "algoritmos-patrones"):
        return str(inferred)
    return "no_declarado"


def _basic_counts(vals_raw: Sequence[Any], coinc_raw: Sequence[Any]) -> Dict[str, Any]:
    vals = [v for v in (_safe_float(x) for x in vals_raw) if v is not None]
    coincide_vals = [c for c in coinc_raw if c in (0, 1)]
    coincide_n = sum(1 for c in coincide_vals if c == 1)
    denom = len(coincide_vals)
    d = stats.descriptive(vals, seed=0, n_boot=2000) if vals else stats.descriptive([], seed=0, n_boot=1)
    d.pop("n_boot", None)
    out = dict(d)
    out["n"] = len(vals_raw)
    out["n_valid"] = len(vals)
    out["n_missing"] = len(vals_raw) - len(vals)
    out["coincide_n"] = coincide_n
    out["coincide_denom"] = denom
    out["coincide_rate"] = (coincide_n / float(denom)) if denom else None
    return out


def _scope_summary(rows_for_metric: Sequence[Dict[str, Any]]) -> Dict[str, Any]:
    vals = [r.get("value") for r in rows_for_metric]
    coincs = [r.get("coincide") for r in rows_for_metric]
    return _basic_counts(vals, coincs)


def _paired_block(pairs: Sequence[Tuple[Optional[float], Optional[float], Optional[int], Optional[int]]], higher_is_better: bool, seed: int = 0) -> Dict[str, Any]:
    diffs_oriented: List[float] = []
    diffs_raw: List[float] = []
    xs: List[float] = []
    ys: List[float] = []
    b = 0
    c = 0
    both1 = 0
    both0 = 0
    for vs, vn, cs, cn in pairs:
        if vs is not None and vn is not None:
            raw_d = float(vs) - float(vn)
            ori_d = raw_d if higher_is_better else -raw_d
            diffs_raw.append(raw_d)
            diffs_oriented.append(ori_d)
            xs.append(float(vs))
            ys.append(float(vn))
        if cs in (0, 1) and cn in (0, 1):
            if cs == 1 and cn == 0:
                b += 1
            elif cs == 0 and cn == 1:
                c += 1
            elif cs == 1 and cn == 1:
                both1 += 1
            else:
                both0 += 1
    n_pairs = len(diffs_oriented)
    full = stats.paired_full_analysis(diffs_oriented, seed=seed) if n_pairs else {
        "n_pairs": 0, "mean_diff": None, "sd_diff": None, "median_diff": None,
        "diff_ci95_t_low": None, "diff_ci95_t_high": None, "p_wilcoxon": None, "p_t": None,
        "cohen_dz": None, "rank_biserial": None, "hodges_lehmann": None, "p_perm": None,
        "p_wilcoxon_normal": None,
    }
    mc = stats.mcnemar_exact(b, c)
    return {
        "n_pairs": n_pairs,
        "n_pairs_coincide": b + c + both1 + both0,
        "skills_mean": util.mean(xs) if xs else None,
        "no_skills_mean": util.mean(ys) if ys else None,
        "raw_mean_diff_skills_minus_no_skills": util.mean(diffs_raw) if diffs_raw else None,
        "oriented_mean_diff_positive_means_skills_better": full.get("mean_diff"),
        "oriented_median_diff": full.get("median_diff"),
        "oriented_ci95_t_low": full.get("diff_ci95_t_low"),
        "oriented_ci95_t_high": full.get("diff_ci95_t_high"),
        "cohen_dz": full.get("cohen_dz"),
        "rank_biserial": full.get("rank_biserial"),
        "hodges_lehmann": full.get("hodges_lehmann"),
        "p_wilcoxon": full.get("p_wilcoxon"),
        "p_t": full.get("p_t"),
        "p_perm": full.get("p_perm"),
        "wilcoxon": full,
        "mcnemar": {"b_skills_only_1": b, "c_no_skills_only_1": c, "both_1": both1, "both_0": both0, "p_exact": mc["p_exact"]},
    }


def load_run_state(run_dir: Path) -> Dict[str, Any]:
    run_dir = Path(run_dir)
    manifest_path = run_dir / "manifest.json"
    if not manifest_path.is_file():
        raise FileNotFoundError("No existe manifest.json en %s" % run_dir)
    manifest = util.read_json(manifest_path)
    snap_path = run_dir / "prompts_snapshot.json"
    items_by_id: Dict[str, Dict[str, Any]] = {}
    if snap_path.is_file():
        snap = util.read_json(snap_path)
        items_by_id = dict(snap.get("items") or {})
    if not items_by_id:
        from experiment import items as items_mod
        for it in items_mod.load_items(level="both"):
            items_by_id[it["id"]] = it

    catalog = metrics_det.load_catalog()
    skill_corpus = None
    snap_skills: Dict[str, Dict[str, Any]] = {}
    if (run_dir / "skills_snapshot" / "manifest.json").is_file():
        snap_skills = skills_repo.load_snapshot_skills(run_dir, "L5")
        skill_corpus = metrics_det.skill_corpus_from_snapshot(snap_skills)

    j_backend = manifest.get("judge_backend") or "ollama"
    j_model = effective_judge_model(j_backend, manifest.get("judge_model"))

    answers: Dict[str, Dict[str, Any]] = {}
    judges: Dict[str, Dict[str, Any]] = {}
    scores: Dict[str, Dict[str, Any]] = {}
    for t in manifest.get("tasks", []):
        tid = t["task_id"]
        cond = t.get("condition") or "unknown"
        candidates = [
            run_dir / "answers" / cond / (tid + ".json"),
            run_dir / "answers" / (tid + ".json"),
        ]
        ans_path = next((p for p in candidates if p.is_file()), candidates[0])
        ans = util.read_json(ans_path) if ans_path.is_file() else None
        jrec = None
        jp = run_dir / "judgments" / (tid + ".json")
        if jp.is_file():
            try:
                jrec = util.read_json(jp)
            except Exception:
                jrec = None
        if jrec is None and isinstance(ans, dict) and isinstance(ans.get("judge"), dict):
            jrec = ans["judge"]
        answers[tid] = ans or {}
        judges[tid] = jrec or {}
        if ans and ans.get("status") == "ok" and str(ans.get("response_text") or "").strip():
            level = t["level"]
            item = items_by_id.get(t["item_id"]) or {
                "id": t["item_id"], "level": level, "expected_inferred_level": levels.EXPECTED_INFERRED_LEVEL_BY_LEVEL[level],
                "requirements": [], "metrics_spec": {},
            }
            sha = util.sha256_text(ans["response_text"])
            jvalid = jrec is not None and judge.is_judgment_valid(jrec, sha, j_backend, j_model, level)
            j_pass = jrec if jvalid else None
            tok = ans.get("tokens") if isinstance(ans.get("tokens"), dict) else {}
            op = {"tokens": tok, "tokens_output": tok.get("output") if isinstance(tok, dict) else None}
            sc = metrics_det.score_response(
                level, item, ans["response_text"], operational=op, judge_score=j_pass,
                skill_corpus=skill_corpus, catalog=catalog,
            )
            scores[tid] = sc
        else:
            scores[tid] = {}
    return {
        "run_dir": run_dir,
        "manifest": manifest,
        "items_by_id": items_by_id,
        "answers": answers,
        "judges": judges,
        "scores": scores,
        "catalog": catalog,
        "snap_skills": snap_skills,
        "judge_backend": j_backend,
        "judge_model": j_model,
    }


def build_long_rows(state: Dict[str, Any]) -> List[Dict[str, Any]]:
    rows: List[Dict[str, Any]] = []
    manifest = state["manifest"]
    for t in manifest.get("tasks", []):
        tid = t["task_id"]
        ans = state["answers"].get(tid) or {}
        sc = state["scores"].get(tid) or {}
        mmap = sc.get("metrics") or {}
        status_ok = bool(ans and ans.get("status") == "ok" and str(ans.get("response_text") or "").strip())
        jrec = state["judges"].get(tid) or {}
        jvalid = False
        if status_ok:
            sha = util.sha256_text(ans["response_text"])
            jvalid = judge.is_judgment_valid(jrec, sha, state["judge_backend"], state["judge_model"], t["level"])
        for mid in levels.GENERIC_METRICS:
            e = mmap.get(mid) or {}
            comp = e.get("components") if isinstance(e.get("components"), dict) else {}
            val = e.get("value") if status_ok else None
            det = e.get("det_score") if status_ok else None
            coinc = e.get("coincide") if status_ok else None
            if mid == "response_tokens":
                lo_t = comp.get("min_tokens") if comp.get("min_tokens") is not None else 750
                hi_t = comp.get("max_tokens") if comp.get("max_tokens") is not None else 2100
                target_rule = "between [%s, %s]" % (lo_t, hi_t)
            else:
                target_rule = "%s %s" % (e.get("operator"), e.get("target"))
            rows.append({
                "task_id": tid,
                "level": t["level"],
                "item_id": t["item_id"],
                "condition": t["condition"],
                "rep": t["rep"],
                "metric_id": mid,
                "value": val,
                "det_score": det,
                "coincide": coinc,
                "inferred_level": (sc.get("inferred_level") if status_ok else None) or "no_declarado",
                "inferred_level_expected": levels.EXPECTED_INFERRED_LEVEL_BY_LEVEL[t["level"]],
                "status": "ok" if status_ok else "error_response",
                "judge_valid": int(jvalid) if mid == "llm_judge_score" else "",
                "target": e.get("target"),
                "operator": e.get("operator"),
                "target_rule": target_rule,
                "criterion": e.get("criterion", ""),
            })
    return rows


def analyze_run(run_dir: Path, seed: int = 0) -> Dict[str, Any]:
    run_dir = Path(run_dir).resolve()
    state = load_run_state(run_dir)
    manifest = state["manifest"]
    catalog = state["catalog"]
    cat_by_id = metrics_det.catalog_metrics_by_id(catalog)
    long_rows = build_long_rows(state)

    res_dir = run_dir / "results"
    summ_dir = res_dir / "metric_summaries"
    summ_dir.mkdir(parents=True, exist_ok=True)

    long_fields = [
        "task_id", "level", "item_id", "condition", "rep", "metric_id", "value", "det_score",
        "coincide", "inferred_level", "inferred_level_expected", "status", "judge_valid",
        "target", "operator", "target_rule", "criterion",
    ]
    _csv_write(res_dir / "metric_iterations_long.csv", long_rows, long_fields)

    tasks_by_id = {t["task_id"]: t for t in manifest.get("tasks", [])}

    scored_wide: List[Dict[str, Any]] = []
    trace_rows: List[Dict[str, Any]] = []
    op_rows: List[Dict[str, Any]] = []
    for t in manifest.get("tasks", []):
        tid = t["task_id"]
        ans = state["answers"].get(tid) or {}
        sc = state["scores"].get(tid) or {}
        mmap = sc.get("metrics") or {}
        item = state["items_by_id"].get(t["item_id"]) or {}
        wrow: Dict[str, Any] = {
            "task_id": tid,
            "level": t["level"],
            "item_id": t["item_id"],
            "category": item.get("category", ""),
            "persona": item.get("persona", ""),
            "condition": t["condition"],
            "rep": t["rep"],
            "status": ans.get("status") or "not_run",
            "inferred_level": (sc.get("inferred_level") if ans.get("status") == "ok" else "") or "no_declarado" if ans.get("status") == "ok" else "",
            "response_sha256": util.sha256_text(ans["response_text"]) if ans.get("response_text") else "",
        }
        trows = {r["metric_id"]: r for r in long_rows if r["task_id"] == tid}
        for mid in levels.GENERIC_METRICS:
            m = mmap.get(mid) or {}
            wrow["%s__value" % mid] = trows[mid]["value"]
            wrow["%s__coincide" % mid] = trows[mid]["coincide"]
            wrow["%s__det" % mid] = trows[mid]["det_score"]
            trace_rows.append({
                "task_id": tid,
                "level": t["level"],
                "item_id": t["item_id"],
                "condition": t["condition"],
                "rep": t["rep"],
                "metric_id": mid,
                "value": trows[mid]["value"],
                "det_score": trows[mid]["det_score"],
                "coincide": trows[mid]["coincide"],
                "target": trows[mid]["target"],
                "operator": trows[mid]["operator"],
                "target_rule": trows[mid]["target_rule"],
                "criterion": trows[mid]["criterion"],
                "prompt_sha256": ans.get("prompt_sha256") or t.get("prompt_sha256", ""),
                "response_sha256": wrow["response_sha256"],
                "item_file": item.get("path", ""),
                "answer_file": str(Path("answers") / (ans.get("condition") or t["condition"]) / (tid + ".json")),
                "judge_backend": state["judge_backend"],
                "judge_model": state["judge_model"],
            })
        scored_wide.append(wrow)
        tok = ans.get("tokens") if isinstance(ans.get("tokens"), dict) else {}
        ah = ans.get("attempts_history") or []
        op_rows.append({
            "task_id": tid,
            "level": t["level"],
            "item_id": t["item_id"],
            "condition": t["condition"],
            "rep": t["rep"],
            "status": ans.get("status") or "not_run",
            "error_kind": ans.get("error_kind") or "",
            "wall_s": ans.get("wall_s"),
            "attempts": len(ah) if isinstance(ah, list) else None,
            "quota_waits": ans.get("quota_waits"),
            "rate_limit_retries": ans.get("rate_limit_retries"),
            "tokens_input": tok.get("input"),
            "tokens_output": tok.get("output"),
            "tokens_reasoning": tok.get("reasoning"),
            "tokens_total": tok.get("total"),
            "cost": ans.get("cost"),
            "skills_loaded_count": ans.get("skills_loaded_count"),
            "skills_loaded": ", ".join(ans.get("skills_loaded") or []),
            "skill_invocations": ans.get("skill_invocations"),
            "skill_attempts": ans.get("skill_attempts"),
            "skill_invoked": int(bool(ans.get("skill_invoked"))) if ans else "",
            "off_level_skills_loaded": ", ".join(ans.get("off_level_skills_loaded") or []),
        })

    _csv_write(res_dir / "scores_per_response.csv", scored_wide)
    _csv_write(res_dir / "traceability.csv", trace_rows)
    _csv_write(res_dir / "operational_summary.csv", op_rows)

    scopes: List[Tuple[str, Optional[str], Optional[str]]] = [
        ("global", None, None),
        ("arm:skills", None, "skills"),
        ("arm:no_skills", None, "no_skills"),
        ("level:L5", "L5", None),
        ("level:L4", "L4", None),
        ("L5:skills", "L5", "skills"),
        ("L5:no_skills", "L5", "no_skills"),
        ("L4:skills", "L4", "skills"),
        ("L4:no_skills", "L4", "no_skills"),
    ]

    summary_csv_rows: List[Dict[str, Any]] = []
    agg: Dict[str, Dict[str, Dict[str, Any]]] = {}
    paired_results: Dict[str, Dict[str, Any]] = {}
    paired_csv_rows: List[Dict[str, Any]] = []

    for mid in levels.GENERIC_METRICS:
        mrows = [r for r in long_rows if r["metric_id"] == mid]
        agg[mid] = {}
        for label, lvl, cond in scopes:
            sub = [r for r in mrows if (lvl is None or r["level"] == lvl) and (cond is None or r["condition"] == cond)]
            s = _scope_summary(sub)
            agg[mid][label] = s
            summary_csv_rows.append({
                "metric_id": mid,
                "name_es": levels.METRIC_INFO[mid]["name_es"],
                "scope": label,
                "level": lvl or "both",
                "condition": cond or "both",
                "type": cat_by_id[mid]["value_type"],
                "unit": cat_by_id[mid].get("unit", ""),
                "higher_is_better": int(bool(cat_by_id[mid].get("higher_is_better", True))),
                "target_desc": (mrows[0]["target_rule"] if mrows else ""),
                **{k: s.get(k) for k in (
                    "n", "n_valid", "n_missing", "mean", "median", "sd", "min", "max", "q1", "q3",
                    "ci95_mean_low", "ci95_mean_high", "ci95_median_low", "ci95_median_high",
                    "coincide_n", "coincide_denom", "coincide_rate",
                )},
            })
        hib = bool(cat_by_id[mid].get("higher_is_better", True))
        paired_results[mid] = {}
        for pscope, lvl in (("both", None), ("L5", "L5"), ("L4", "L4")):
            by_key: Dict[Tuple[str, int], Dict[str, Dict[str, Any]]] = {}
            for r in mrows:
                if r["condition"] not in CONDITIONS:
                    continue
                if lvl is not None and r["level"] != lvl:
                    continue
                key = (r["item_id"], int(r["rep"]))
                by_key.setdefault(key, {})[r["condition"]] = r
            pairs = []
            for key in sorted(by_key.keys()):
                pair = by_key[key]
                rs = pair.get("skills")
                rn = pair.get("no_skills")
                if rs is None or rn is None:
                    continue
                pairs.append((rs.get("value"), rn.get("value"), rs.get("coincide"), rn.get("coincide")))
            pb = _paired_block(pairs, hib, seed=seed)
            pb["scope"] = pscope
            pb["higher_is_better"] = hib
            paired_results[mid][pscope] = pb

    for pscope in ("both", "L5", "L4"):
        pvals_w = [paired_results[mid][pscope].get("p_wilcoxon") for mid in levels.GENERIC_METRICS]
        pvals_mc = [paired_results[mid][pscope]["mcnemar"]["p_exact"] for mid in levels.GENERIC_METRICS]
        holm_w = stats.holm_adjust(pvals_w)
        bh_w = stats.bh_adjust(pvals_w)
        holm_mc = stats.holm_adjust(pvals_mc)
        bh_mc = stats.bh_adjust(pvals_mc)
        for idx, mid in enumerate(levels.GENERIC_METRICS):
            pb = paired_results[mid][pscope]
            pb["p_wilcoxon_holm"] = holm_w[idx]
            pb["p_wilcoxon_bh"] = bh_w[idx]
            pb["mcnemar"]["p_holm"] = holm_mc[idx]
            pb["mcnemar"]["p_bh"] = bh_mc[idx]
            paired_csv_rows.append({
                "scope": pscope,
                "metric_id": mid,
                "name_es": levels.METRIC_INFO[mid]["name_es"],
                "higher_is_better": int(bool(pb["higher_is_better"])),
                "n_pairs": pb["n_pairs"],
                "skills_mean": pb["skills_mean"],
                "no_skills_mean": pb["no_skills_mean"],
                "raw_mean_diff_skills_minus_no_skills": pb["raw_mean_diff_skills_minus_no_skills"],
                "oriented_mean_diff_positive_means_skills_better": pb["oriented_mean_diff_positive_means_skills_better"],
                "oriented_median_diff": pb["oriented_median_diff"],
                "oriented_ci95_t_low": pb["oriented_ci95_t_low"],
                "oriented_ci95_t_high": pb["oriented_ci95_t_high"],
                "cohen_dz": pb["cohen_dz"],
                "rank_biserial": pb["rank_biserial"],
                "p_wilcoxon": pb["p_wilcoxon"],
                "p_wilcoxon_holm": holm_w[idx],
                "p_wilcoxon_bh": bh_w[idx],
                "p_t": pb["p_t"],
                "p_perm": pb["p_perm"],
                "mcnemar_b_skills_only_1": pb["mcnemar"]["b_skills_only_1"],
                "mcnemar_c_no_skills_only_1": pb["mcnemar"]["c_no_skills_only_1"],
                "mcnemar_both_1": pb["mcnemar"]["both_1"],
                "mcnemar_both_0": pb["mcnemar"]["both_0"],
                "p_mcnemar_exact": pb["mcnemar"]["p_exact"],
                "p_mcnemar_holm": holm_mc[idx],
                "p_mcnemar_bh": bh_mc[idx],
            })
    _csv_write(res_dir / "metrics_summary.csv", summary_csv_rows)
    _csv_write(res_dir / "paired_comparisons.csv", paired_csv_rows)

    confusion: Dict[str, Dict[str, Dict[str, int]]] = {}
    for scope_label, lvl_filter, cond_filter in (
        ("global", None, None),
        ("skills", None, "skills"),
        ("no_skills", None, "no_skills"),
        ("L5:skills", "L5", "skills"),
        ("L5:no_skills", "L5", "no_skills"),
        ("L4:skills", "L4", "skills"),
        ("L4:no_skills", "L4", "no_skills"),
    ):
        mat = {lvl: {lbl: 0 for lbl in CONFUSION_LABELS} for lvl in ("L5", "L4")}
        for t in manifest.get("tasks", []):
            if lvl_filter is not None and t["level"] != lvl_filter:
                continue
            if cond_filter is not None and t["condition"] != cond_filter:
                continue
            tid = t["task_id"]
            ans = state["answers"].get(tid) or {}
            sc = state["scores"].get(tid) or {}
            if not (ans.get("status") == "ok" and str(ans.get("response_text") or "").strip()):
                continue
            lbl = _infer_label(sc.get("inferred_level"))
            mat[t["level"]][lbl] += 1
        confusion[scope_label] = mat

    n_tasks_planned = len(manifest.get("tasks", []))
    n_resp_ok = sum(1 for t in manifest.get("tasks", []) if (state["answers"].get(t["task_id"]) or {}).get("status") == "ok" and str((state["answers"].get(t["task_id"]) or {}).get("response_text") or "").strip())
    n_judge_valid = sum(1 for r in long_rows if r["metric_id"] == "llm_judge_score" and r["judge_valid"] == 1)
    counts = {
        "n_tasks_planned": n_tasks_planned,
        "n_responses_ok": n_resp_ok,
        "n_responses_missing_or_error": n_tasks_planned - n_resp_ok,
        "n_judgments_valid": n_judge_valid,
        "completion_rate": (n_resp_ok / float(n_tasks_planned)) if n_tasks_planned else None,
        "judge_coverage_on_ok": (n_judge_valid / float(n_resp_ok)) if n_resp_ok else None,
    }

    metric_csv_cols = [
        "task_id", "level", "item_id", "condition", "rep", "inferred_level",
        "value", "coincide", "det_score", "status", "target_rule", "criterion",
    ]
    per_metric_iteration_md: Dict[str, str] = {}
    for mid in levels.GENERIC_METRICS:
        mrows = [r for r in long_rows if r["metric_id"] == mid]
        mrows.sort(key=lambda r: (r["item_id"], r["condition"], int(r["rep"])))
        mcsv = summ_dir / (mid + ".csv")
        _csv_write(mcsv, [{k: r.get(k) for k in metric_csv_cols} for r in mrows], metric_csv_cols)

        meta = cat_by_id[mid]
        hib = bool(meta.get("higher_is_better", True))
        md_lines = [
            "# %s (`%s`)" % (levels.METRIC_INFO[mid]["name_es"], mid),
            "",
            "- Tipo: `%s` · Unidad: %s · Dirección: %s · Criterio: `%s`" % (meta.get("value_type"), meta.get("unit", ""), "mayor es mejor" if hib else "menor es mejor", mrows[0]["target_rule"] if mrows else ""),
            "- Descripción: %s" % levels.METRIC_INFO[mid]["description"],
            "- Fórmula determinista: %s" % levels.METRIC_INFO[mid]["formula_det"],
            "- Qué penaliza: %s" % levels.METRIC_INFO[mid]["penalizes"],
            "",
            "## Resumen global y por brazo / nivel",
            "",
        ]
        srows_md = []
        for label in ("global", "arm:skills", "arm:no_skills", "level:L5", "level:L4", "L5:skills", "L5:no_skills", "L4:skills", "L4:no_skills"):
            s = agg[mid][label]
            srows_md.append([
                "`%s`" % label, s["n"], s["n_valid"], s["n_missing"], _fmt(s["mean"]), _fmt(s["median"]),
                _fmt(s["sd"]), _fmt(s["min"]), _fmt(s["max"]),
                "%s–%s" % (_fmt(s["ci95_mean_low"]), _fmt(s["ci95_mean_high"])),
                "%d/%d (%s)" % (s["coincide_n"], s["coincide_denom"], _fmt(s["coincide_rate"])),
            ])
        md_lines.append(md_table(
            ["Ámbito", "n", "n_valid", "n_missing", "media", "mediana", "SD", "mín", "máx", "IC95 media (t)", "coincide (tasa)"],
            srows_md,
        ))
        md_lines.append("")
        pb = paired_results[mid]["both"]
        md_lines.extend([
            "## Comparación pareada `skills` vs `no_skills` (ámbito `both`)",
            "",
            "- Pares con `value` válido en ambos brazos: `%d`" % pb["n_pairs"],
            "- Media `skills`: `%s` · Media `no_skills`: `%s` · Diferencia bruta (`skills − no_skills`): `%s`" % (
                _fmt(pb["skills_mean"]), _fmt(pb["no_skills_mean"]), _fmt(pb["raw_mean_diff_skills_minus_no_skills"])
            ),
            "- Diferencia media **orientada** (positivo = mejor con skills según `higher_is_better`): `%s` (IC95 t: `%s` a `%s`)" % (
                _fmt(pb["oriented_mean_diff_positive_means_skills_better"]), _fmt(pb["oriented_ci95_t_low"]), _fmt(pb["oriented_ci95_t_high"])
            ),
            "- Wilcoxon pareado (diferencias orientadas): `p = %s` (Holm: `%s`, BH: `%s`), Cohen's dz = `%s`, rank-biserial = `%s`" % (
                _fmt(pb["p_wilcoxon"]), _fmt(pb["p_wilcoxon_holm"]), _fmt(pb["p_wilcoxon_bh"]), _fmt(pb["cohen_dz"]), _fmt(pb["rank_biserial"])
            ),
            "- McNemar exacto sobre `coincide` (pares discordantes `skills`=1/`no_skills`=0: `b = %d`; inversos: `c = %d`): `p = %s` (Holm: `%s`, BH: `%s`)" % (
                pb["mcnemar"]["b_skills_only_1"], pb["mcnemar"]["c_no_skills_only_1"], _fmt(pb["mcnemar"]["p_exact"]), _fmt(pb["mcnemar"]["p_holm"]), _fmt(pb["mcnemar"]["p_bh"])
            ),
            "",
            "## Todas las iteraciones (sin filtrar)",
            "",
            md_table(
                ["task_id", "level", "item_id", "condition", "rep", "value", "coincide", "inferred_level"],
                [
                    [
                        "`%s`" % r["task_id"], r["level"], r["item_id"], r["condition"], r["rep"],
                        _fmt(r["value"]), ("—" if r["coincide"] is None else str(r["coincide"])), r["inferred_level"],
                    ]
                    for r in mrows
                ],
            ),
            "",
        ])
        per_metric_iteration_md[mid] = "\n".join(md_lines)
        util.write_text_atomic(summ_dir / (mid + ".md"), "\n".join(md_lines))

    main_sections: List[str] = []
    main_sections.append("# Resumen de métricas del experimento")
    main_sections.append("")
    main_sections.append(
        "Generado automáticamente por `experiment/analyze.py` a partir de `manifest.json`, `answers/*.json` y `judgments/*.json` "
        "de esta corrida. Directorio de la corrida: `%s`." % run_dir
    )
    main_sections.append("")
    main_sections.append("## 0. Diseño y completitud de la corrida")
    main_sections.append("")
    main_sections.extend([
        "- Nivel(es): `%s` · Repeticiones por (ítem, brazo): `%s` · Modelo candidato: `%s`" % (
            manifest.get("level"), manifest.get("repetitions"), manifest.get("model")
        ),
        "- Brazos comparados: `skills` (las 8 skills habilitadas, routing libre) y `no_skills` (skills denegadas), formulando **las mismas preguntas** de cada nivel en ambos brazos con **prompt neutro** (el modelo infiere y declara `NIVEL_INFERIDO`).",
        "- Modo mock: `%s` · Juez: backend `%s`, modelo `%s` (prompt_version `%s`)." % (
            manifest.get("mock"), state["judge_backend"], state["judge_model"], levels.JUDGE_PROMPT_VERSION
        ),
        "- Tareas planificadas: **%d** · Respuestas válidas de OpenCode: **%d** (%.1f %%) · Fallidas/pendientes: **%d**." % (
            counts["n_tasks_planned"], counts["n_responses_ok"], (counts["completion_rate"] or 0.0) * 100.0, counts["n_responses_missing_or_error"]
        ),
        "- Juicios LLM válidos sobre respuestas válidas: **%d / %d** (%s %%)." % (
            counts["n_judgments_valid"], counts["n_responses_ok"],
            _fmt((counts["judge_coverage_on_ok"] or 0.0) * 100.0, 1),
        ),
        "- **Regla de lectura**: cada métrica tiene su unidad y dirección (`higher_is_better`); nunca se promedia `value` entre métricas distintas. Para comparar éxito global se usa `coincide_rate = coincide==1 / coincide válido` (proporción de veces que cada métrica cumple su umbral propio). Ausencia de juicio válido deja `llm_judge_score` en `None` (cuenta en `n_missing`, jamás como 0).",
    ])

    main_sections.append("## 1. Definición de las 6 métricas genéricas")
    main_sections.append("")
    def_rows = []
    for mid in levels.GENERIC_METRICS:
        meta = cat_by_id[mid]
        mrow0 = next((r for r in long_rows if r["metric_id"] == mid), {})
        target_txt = mrow0.get("target_rule") or ""
        def_rows.append([
            "`%s`" % mid,
            levels.METRIC_INFO[mid]["name_es"],
            meta.get("value_type"),
            "↑ mayor mejor" if meta.get("higher_is_better", True) else "↓ menor mejor",
            target_txt,
            meta.get("unit", ""),
        ])
    main_sections.append(md_table(["ID", "Nombre", "Tipo", "Dirección", "Objetivo por defecto", "Unidad"], def_rows))
    main_sections.append("")
    for mid in levels.GENERIC_METRICS:
        main_sections.append("- **`%s`**: %s *Fórmula*: %s" % (mid, levels.METRIC_INFO[mid]["description"], levels.METRIC_INFO[mid]["formula_det"]))
    main_sections.append("")

    main_sections.append("## 2. Resumen global de cada métrica")
    main_sections.append("")
    glob_rows = []
    for mid in levels.GENERIC_METRICS:
        s = agg[mid]["global"]
        glob_rows.append([
            "`%s`" % mid, s["n"], s["n_valid"], s["n_missing"], _fmt(s["mean"]), _fmt(s["median"]),
            _fmt(s["sd"]), _fmt(s["min"]), _fmt(s["max"]),
            "[%s, %s]" % (_fmt(s["ci95_mean_low"]), _fmt(s["ci95_mean_high"])),
            "%d/%d (%s)" % (s["coincide_n"], s["coincide_denom"], _fmt(s["coincide_rate"])),
        ])
    main_sections.append(md_table(["Métrica", "n", "n_valid", "n_missing", "media", "mediana", "SD", "min", "max", "IC95 media", "coincide (tasa)"], glob_rows))
    main_sections.append("")

    main_sections.append("## 3. Desglose por brazo y por nivel (valor de la métrica y `coincide_rate`)")
    main_sections.append("")
    for label, title in (("arm:skills", "Brazo `skills` (global, ambos niveles)"), ("arm:no_skills", "Brazo `no_skills` (global, ambos niveles)"), ("level:L5", "Nivel `L5` (ambos brazos)"), ("level:L4", "Nivel `L4` (ambos brazos)")):
        main_sections.append("### %s" % title)
        main_sections.append("")
        rows = []
        for mid in levels.GENERIC_METRICS:
            s = agg[mid][label]
            rows.append(["`%s`" % mid, s["n"], s["n_valid"], s["n_missing"], _fmt(s["mean"]), _fmt(s["median"]), _fmt(s["sd"]), _fmt(s["coincide_rate"]), "%d/%d" % (s["coincide_n"], s["coincide_denom"])])
        main_sections.append(md_table(["Métrica", "n", "n_valid", "n_missing", "media", "mediana", "SD", "coincide_rate", "coincide n/N"], rows))
        main_sections.append("")

    for lvl in ("L5", "L4"):
        main_sections.append("### Comparación de brazos dentro de nivel `%s`" % lvl)
        main_sections.append("")
        rows = []
        for mid in levels.GENERIC_METRICS:
            s_s = agg[mid]["%s:skills" % lvl]
            s_n = agg[mid]["%s:no_skills" % lvl]
            rows.append([
                "`%s`" % mid,
                "%s (c=%s)" % (_fmt(s_s["mean"]), _fmt(s_s["coincide_rate"])),
                "%s (c=%s)" % (_fmt(s_n["mean"]), _fmt(s_n["coincide_rate"])),
                "%s" % _fmt(s_s["mean"] - s_n["mean"]) if s_s["mean"] is not None and s_n["mean"] is not None else "—",
            ])
        main_sections.append(md_table(["Métrica", "skills: media (coincide_rate)", "no_skills: media (coincide_rate)", "Δ media bruta (skills − no_skills)"], rows))
        main_sections.append("")

    main_sections.append("## 4. Comparaciones pareadas `skills` vs `no_skills` (test de Wilcoxon, McNemar y corrección múltiple)")
    main_sections.append("")
    main_sections.append(
        "Las diferencias se orientan con `higher_is_better`: `oriented_diff = +1 * (skills − no_skills)` cuando mayor es mejor "
        "(métricas binarias, `user_query_coverage`, `llm_judge_score`) y `−1 * (skills − no_skills)` cuando menor es mejor "
        "(`response_tokens`, `semantic_deviation_vs_skill`). Por tanto un `oriented_mean_diff` positivo favorece a `skills`."
    )
    main_sections.append("")
    for pscope in ("both", "L5", "L4"):
        main_sections.append("### Ámbito `%s`" % pscope)
        main_sections.append("")
        rows = []
        for mid in levels.GENERIC_METRICS:
            pb = paired_results[mid][pscope]
            mc = pb["mcnemar"]
            rows.append([
                "`%s`" % mid,
                pb["n_pairs"],
                _fmt(pb["skills_mean"]),
                _fmt(pb["no_skills_mean"]),
                _fmt(pb["raw_mean_diff_skills_minus_no_skills"]),
                _fmt(pb["oriented_mean_diff_positive_means_skills_better"]),
                _fmt(pb["cohen_dz"]),
                _fmt(pb["p_wilcoxon"]),
                _fmt(pb["p_wilcoxon_holm"]),
                _fmt(pb["p_wilcoxon_bh"]),
                "%d / %d (p=%s, Holm=%s)" % (mc["b_skills_only_1"], mc["c_no_skills_only_1"], _fmt(mc["p_exact"]), _fmt(mc["p_holm"])),
            ])
        main_sections.append(md_table(
            ["Métrica", "pares", "media skills", "media no_skills", "Δ bruta", "Δ orientada", "dz", "p Wilcoxon", "p Holm", "p BH", "McNemar b/c (p exacta, Holm)"],
            rows,
        ))
        main_sections.append("")

    main_sections.append("## 5. Matriz de confusión del nivel inferido (`NIVEL_INFERIDO`)")
    main_sections.append("")
    main_sections.append(
        "Filas = nivel esperado del ítem; columnas = nivel declarado por el modelo (`no_declarado` incluye respuestas sin etiqueta válida; "
        "solo se cuentan respuestas con estado `ok`)."
    )
    main_sections.append("")
    for ckey, title in (("skills", "Brazo `skills`"), ("no_skills", "Brazo `no_skills`"), ("L5:skills", "Nivel `L5` · brazo `skills`"), ("L5:no_skills", "Nivel `L5` · brazo `no_skills`"), ("L4:skills", "Nivel `L4` · brazo `skills`"), ("L4:no_skills", "Nivel `L4` · brazo `no_skills`")):
        main_sections.append("### %s" % title)
        main_sections.append("")
        mat = confusion[ckey]
        main_sections.append(md_table(
            ["Esperado \\ Declarado"] + list(CONFUSION_LABELS) + ["Total ok"],
            [
                ["`%s`" % lvl] + [mat[lvl][lbl] for lbl in CONFUSION_LABELS] + [sum(mat[lvl].values())]
                for lvl in ("L5", "L4")
            ],
        ))
        main_sections.append("")

    main_sections.append("## 6. Tabla pivote por interacción y condición: `value (coincide)`")
    main_sections.append("")
    main_sections.append("Formato de cada celda: `valor (coincide)` con `coincide` ∈ {0, 1} (`—` = sin dato válido).")
    main_sections.append("")
    item_ids_sorted = sorted(set(t["item_id"] for t in manifest.get("tasks", [])))
    for lvl in ("L5", "L4"):
        ids_sub = [iid for iid in item_ids_sorted if iid.startswith(lvl + "_")]
        if not ids_sub:
            continue
        main_sections.append("### Pivote de interacciones `%s`" % lvl)
        main_sections.append("")
        headers = ["item_id", "condición"] + ["`%s`" % mid.replace("_", " ") for mid in levels.GENERIC_METRICS]
        rows = []
        for iid in ids_sub:
            for cond in CONDITIONS:
                sub = [
                    r for r in long_rows
                    if r["item_id"] == iid and r["condition"] == cond
                ]
                by_mid_rep: Dict[str, List[Dict[str, Any]]] = {mid: [] for mid in levels.GENERIC_METRICS}
                for r in sub:
                    by_mid_rep[r["metric_id"]].append(r)
                cells = []
                for mid in levels.GENERIC_METRICS:
                    rr = sorted(by_mid_rep[mid], key=lambda x: int(x["rep"]))
                    parts = []
                    for r in rr:
                        cs = "—" if r["coincide"] is None else str(r["coincide"])
                        parts.append("%s (%s)" % (_fmt(r["value"], 3), cs))
                    cells.append(" / ".join(parts) if parts else "—")
                rows.append(["`%s`" % iid, "`%s`" % cond] + cells)
        main_sections.append(md_table(headers, rows))
        main_sections.append("")

    main_sections.append("## 7. Resumen de TODAS las iteraciones de cada métrica")
    main_sections.append("")
    main_sections.append("Los 6 ficheros individuales están también en `results/metric_summaries/<metric_id>.md` y `.csv`, y el formato largo completo en `results/metric_iterations_long.csv`.")
    main_sections.append("")
    for mid in levels.GENERIC_METRICS:
        mrows = [r for r in long_rows if r["metric_id"] == mid]
        mrows.sort(key=lambda r: (r["item_id"], r["condition"], int(r["rep"])))
        main_sections.append("### `%s` (%d iteraciones registradas)" % (mid, len(mrows)))
        main_sections.append("")
        main_sections.append(md_table(
            ["task_id", "level", "item_id", "condition", "rep", "value", "coincide", "inferred_level"],
            [
                [
                    "`%s`" % r["task_id"], r["level"], r["item_id"], r["condition"], r["rep"],
                    _fmt(r["value"]), ("—" if r["coincide"] is None else str(r["coincide"])), r["inferred_level"],
                ]
                for r in mrows
            ],
        ))
        main_sections.append("")

    resumen_md_text = "\n\n".join(x for x in main_sections if x != "") + "\n"
    util.write_text_atomic(run_dir / "RESUMEN_METRICAS.md", resumen_md_text)

    idx_s0 = next(i for i, s in enumerate(main_sections) if s.startswith("## 0."))
    resumen_body_md = "\n\n".join(x for x in main_sections[idx_s0:] if x != "")

    report_md_lines = [
        "# Informe experimental de skills por nivel de abstracción",
        "",
        "Resumen completo orientado a lectura rápida. Para el detalle exhaustivo de métricas y todas las iteraciones véase "
        "`RESUMEN_METRICAS.md` (raíz de la corrida) y `results/metric_summaries/`.",
        "",
        resumen_body_md,
        "",
        "## 8. Operativa y uso de skills",
        "",
    ]
    op_agg_rows = []
    op_agg_struct: List[Dict[str, Any]] = []
    for cond in CONDITIONS + ("all",):
        sub = [r for r in op_rows if cond == "all" or r["condition"] == cond]
        ok_sub = [r for r in sub if r["status"] == "ok"]
        walls = [float(r["wall_s"]) for r in ok_sub if r.get("wall_s") is not None]
        tok_out = [float(r["tokens_output"]) for r in ok_sub if r.get("tokens_output") is not None]
        sk_cnt = [float(r["skills_loaded_count"] or 0) for r in ok_sub]
        prim_hits = 0
        prim_tot = 0
        off_lvl = 0
        for r in ok_sub:
            item = state["items_by_id"].get(r["item_id"]) or {}
            ps = item.get("primary_skill")
            loaded = [s.strip() for s in str(r["skills_loaded"] or "").split(",") if s.strip()]
            if ps:
                prim_tot += 1
                if ps in loaded:
                    prim_hits += 1
            for s in loaded:
                if s in levels.SKILLS_BY_LEVEL.get(r["level"], []):
                    continue
                off_lvl += 1
        mean_wall = util.mean(walls) if walls else None
        mean_tok = util.mean(tok_out) if tok_out else None
        mean_sk = util.mean(sk_cnt) if sk_cnt else None
        op_agg_rows.append([
            "`%s`" % cond, len(sub), len(ok_sub), _fmt(mean_wall, 1),
            _fmt(mean_tok, 1), _fmt(mean_sk, 2),
            "%d/%d" % (prim_hits, prim_tot), off_lvl,
        ])
        op_agg_struct.append({
            "condition": cond, "n_tasks": len(sub), "n_ok": len(ok_sub),
            "wall_s_mean": mean_wall, "tokens_output_mean": mean_tok,
            "skills_loaded_mean": mean_sk, "primary_skill_hits": prim_hits,
            "primary_skill_total": prim_tot, "off_level_skill_loads": off_lvl,
        })
    report_md_lines.append(md_table(
        ["Brazo", "tareas", "ok", "wall_s media", "tokens_out media", "skills cargadas (media)", "skill primaria cargada", "skills de otro grupo cargadas"],
        op_agg_rows,
    ))
    report_md_lines.extend([
        "",
        "## 9. Archivos generados",
        "",
        "- `RESUMEN_METRICAS.md`: definición, resumen global, desglose por nivel/brazo, pareado con Holm/BH y McNemar, matriz de confusión, pivote por interacción y todas las iteraciones.",
        "- `results/metric_summaries/<metric_id>.md` y `.csv`: las 6 métricas con todas sus iteraciones.",
        "- `results/metric_iterations_long.csv`, `results/metrics_summary.csv`, `results/scores_per_response.csv`, `results/paired_comparisons.csv`, `results/operational_summary.csv`, `results/traceability.csv`, `results/stats.json`.",
        "- `results/report.md` y `results/report.html` (autónomo con gráficos SVG).",
        "",
    ])
    report_md_text = "\n".join(report_md_lines)
    util.write_text_atomic(res_dir / "report.md", report_md_text)

    svgs = _build_svgs(agg, paired_results, confusion)
    html_text = _build_html(report_md_text, main_sections, svgs, agg, confusion)
    util.write_text_atomic(res_dir / "report.html", html_text)

    stats_payload = {
        "version": "2.0.0",
        "generated_at": util.utc_now_iso(),
        "run_dir": str(run_dir),
        "manifest": {
            k: manifest.get(k)
            for k in ("level", "levels", "conditions", "repetitions", "model", "mock", "judge_backend", "judge_model", "created_at", "seed")
        },
        "counts": counts,
        "metric_meta": {
            mid: {
                "name_es": levels.METRIC_INFO[mid]["name_es"],
                "value_type": cat_by_id[mid].get("value_type"),
                "unit": cat_by_id[mid].get("unit"),
                "higher_is_better": cat_by_id[mid].get("higher_is_better"),
            }
            for mid in levels.GENERIC_METRICS
        },
        "summary": agg,
        "paired": paired_results,
        "confusion_inferred_level": confusion,
        "operational_by_arm": op_agg_struct,
    }
    util.write_json_atomic(res_dir / "stats.json", _json_clean(stats_payload))

    return {
        "run_dir": str(run_dir),
        "counts": counts,
        "summary": agg,
        "paired": paired_results,
        "confusion": confusion,
        "paths": {
            "resumen": str(run_dir / "RESUMEN_METRICAS.md"),
            "metric_summaries_dir": str(summ_dir),
            "report_md": str(res_dir / "report.md"),
            "report_html": str(res_dir / "report.html"),
            "stats_json": str(res_dir / "stats.json"),
        },
    }


def _svg_bar_rows(rows: Sequence[Tuple[str, float, str]], width: int = 860, bar_h: int = 26, max_val: Optional[float] = None) -> str:
    vals = [r[1] for r in rows if r[1] is not None]
    mv = max_val if max_val is not None else (max(vals) if vals else 1.0)
    if mv <= 0:
        mv = 1.0
    left = 300
    bar_w_max = width - left - 80
    height = 40 + len(rows) * (bar_h + 10)
    parts = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d" font-family="Segoe UI, Arial, sans-serif" font-size="12">' % (width, height, width, height),
        '<rect width="100%" height="100%" fill="#ffffff"/>',
    ]
    for i, (lbl, val, color) in enumerate(rows):
        y = 30 + i * (bar_h + 10)
        v = float(val) if val is not None else 0.0
        w = max(0.0, min(bar_w_max, (v / mv) * bar_w_max))
        parts.append('<text x="8" y="%d" fill="#1f2937">%s</text>' % (y + bar_h - 8, escape(lbl[:48])))
        parts.append('<rect x="%d" y="%d" width="%.1f" height="%d" fill="%s" rx="3"/>' % (left, y, w, bar_h, color))
        parts.append('<text x="%d" y="%d" fill="#111827">%s</text>' % (left + int(w) + 6, y + bar_h - 8, escape(_fmt(val, 3))))
    parts.append("</svg>")
    return "\n".join(parts)


def _build_svgs(agg: Dict[str, Any], paired_results: Dict[str, Any], confusion: Dict[str, Any]) -> List[str]:
    svgs: List[str] = []
    rows_cr = []
    for mid in levels.GENERIC_METRICS:
        cs = agg[mid]["arm:skills"]["coincide_rate"]
        cn = agg[mid]["arm:no_skills"]["coincide_rate"]
        short = mid.replace("_", " ")
        rows_cr.append(("%s · skills" % short, cs if cs is not None else 0.0, "#2563eb"))
        rows_cr.append(("%s · no_skills" % short, cn if cn is not None else 0.0, "#94a3b8"))
    svgs.append('<h3>Tasa de cumplimiento del criterio propio (`coincide_rate`) por brazo</h3>' + _svg_bar_rows(rows_cr, max_val=1.0))

    rows_pd = []
    for mid in levels.GENERIC_METRICS:
        pb = paired_results[mid]["both"]
        v = pb["oriented_mean_diff_positive_means_skills_better"]
        rows_pd.append((mid, v, "#059669" if (v is not None and v >= 0) else "#dc2626"))
    left = 300
    width = 860
    height = 40 + len(rows_pd) * 36
    max_abs = max([abs(r[1]) for r in rows_pd if r[1] is not None] + [1e-9])
    p = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d" font-family="Segoe UI, Arial, sans-serif" font-size="12">' % (width, height, width, height),
        '<rect width="100%" height="100%" fill="#ffffff"/>',
        '<line x1="%d" y1="15" x2="%d" y2="%d" stroke="#6b7280" stroke-dasharray="4,4"/>' % (left, left, height - 20),
    ]
    for i, (lbl, val, color) in enumerate(rows_pd):
        y = 28 + i * 36
        v = float(val) if val is not None else 0.0
        half = 210.0
        bw = (abs(v) / max_abs) * half if max_abs else 0
        x = left if v >= 0 else left - bw
        p.append('<text x="8" y="%d" fill="#1f2937">%s</text>' % (y + 15, escape(lbl[:48])))
        p.append('<rect x="%.1f" y="%d" width="%.1f" height="22" fill="%s" rx="2"/>' % (x, y, bw, color))
        p.append('<text x="%d" y="%d" fill="#111827">%s</text>' % (int(left + (bw if v >= 0 else -bw) + (6 if v >= 0 else -50)), y + 15, escape(_fmt(val, 4))))
    p.append("</svg>")
    svgs.append('<h3>Diferencia pareada orientada (positivo = mejor con `skills` en su escala propia)</h3>' + "\n".join(p))
    return svgs


def _md_to_simple_html(md_text: str) -> str:
    lines = md_text.splitlines()
    out: List[str] = []
    in_table = False
    in_list = False
    for ln in lines:
        s = ln.rstrip()
        is_tbl = s.startswith("|")
        is_list = s.startswith("- ")
        if in_table and not is_tbl:
            out.append("</tbody></table>")
            in_table = False
        if in_list and not is_list:
            out.append("</ul>")
            in_list = False
        if not s:
            continue
        if is_tbl:
            cells = [c.strip() for c in s.strip("|").split("|")]
            if all(set(c) <= set("-: ") for c in cells):
                continue
            if not in_table:
                out.append('<table><thead><tr>' + "".join("<th>%s</th>" % _inline_md(c) for c in cells) + "</tr></thead><tbody>")
                in_table = True
            else:
                out.append("<tr>" + "".join("<td>%s</td>" % _inline_md(c) for c in cells) + "</tr>")
            continue
        if is_list:
            if not in_list:
                out.append("<ul>")
                in_list = True
            out.append("<li>%s</li>" % _inline_md(s[2:]))
            continue
        if s.startswith("#### "):
            out.append("<h4>%s</h4>" % _inline_md(s[5:]))
        elif s.startswith("### "):
            out.append("<h3>%s</h3>" % _inline_md(s[4:]))
        elif s.startswith("## "):
            out.append("<h2>%s</h2>" % _inline_md(s[3:]))
        elif s.startswith("# "):
            out.append("<h1>%s</h1>" % _inline_md(s[2:]))
        else:
            out.append("<p>%s</p>" % _inline_md(s))
    if in_table:
        out.append("</tbody></table>")
    if in_list:
        out.append("</ul>")
    return "\n".join(out)


def _inline_md(s: str) -> str:
    import re
    esc = escape(s)
    esc = re.sub(r"`([^`]+)`", r"<code>\1</code>", esc)
    esc = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", esc)
    esc = re.sub(r"\*([^*]+)\*", r"<em>\1</em>", esc)
    return esc


def _build_html(report_md: str, main_sections: List[str], svgs: List[str], agg: Dict[str, Any], confusion: Dict[str, Any]) -> str:
    css = """
body { font-family: 'Segoe UI', Arial, sans-serif; margin: 24px auto; max-width: 1280px; color: #111827; line-height: 1.45; }
h1, h2, h3 { color: #0f172a; }
table { border-collapse: collapse; width: 100%; margin: 10px 0 22px 0; font-size: 12.5px; }
th, td { border: 1px solid #d1d5db; padding: 5px 7px; text-align: left; vertical-align: top; }
th { background: #f1f5f9; }
tr:nth-child(even) td { background: #fafafa; }
code { background: #f3f4f6; padding: 1px 4px; border-radius: 3px; font-size: 12px; }
.card { background: #f8fafc; border: 1px solid #e2e8f0; border-radius: 8px; padding: 12px 16px; margin: 14px 0; }
"""
    parts = [
        "<!DOCTYPE html>",
        '<html lang="es"><head><meta charset="utf-8">',
        '<meta name="viewport" content="width=device-width, initial-scale=1">',
        "<title>Informe experimental de skills por nivel</title>",
        "<style>%s</style></head><body>" % css,
        "<h1>Informe experimental: skills por nivel de abstracción (L5 vs L4)</h1>",
        '<div class="card"><p>Gráficos comparativos de <code>coincide_rate</code> y diferencias pareadas orientadas. '
        'El detalle numérico completo y todas las iteraciones se encuentran en la sección de tablas inferior y en '
        '<code>RESUMEN_METRICAS.md</code>.</p></div>',
    ]
    for s in svgs:
        parts.append(s)
    idx_s0 = next(i for i, s in enumerate(main_sections) if s.startswith("## 0."))
    body_md = "\n\n".join(s for s in main_sections[idx_s0:] if s != "")
    parts.append(_md_to_simple_html(body_md))
    parts.append("</body></html>")
    return "\n".join(parts)
