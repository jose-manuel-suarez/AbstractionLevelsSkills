from __future__ import annotations

import copy
import json
import math
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

from experiment import PROJECT_ROOT, levels, util

METRICS_DIR = PROJECT_ROOT / "metrics"
CATALOG_PATH = METRICS_DIR / "catalog.json"

_CATALOG_CACHE: Optional[Dict[str, Any]] = None
_CORPUS_CACHE: Dict[str, str] = {}
_CORPUS_TF_CACHE: Dict[str, Dict[str, int]] = {}

SPANISH_STOPWORDS = {
    "para", "como", "esta", "este", "estos", "estas", "entre", "sobre", "desde", "hasta", "donde", "cuando",
    "porque", "pero", "sino", "tambien", "mismo", "misma", "mismos", "mismas", "cada", "otros", "otras", "otro", "otra",
    "tiene", "tienen", "tener", "hacer", "hace", "hacen", "puede", "pueden", "debe", "deben", "deberia", "deberian",
    "esta", "estan", "estan", "estado", "estar", "esta", "ser", "son", "sea", "sean", "sido", "siendo", "como",
    "cuyo", "cuya", "cuyos", "cuyas", "aquellos", "aquellas", "dicho", "dicha", "todos", "todas", "todo", "toda",
    "parte", "partes", "forma", "formas", "caso", "casos", "nivel", "niveles", "modo", "modos", "tipo", "tipos",
    "traves", "mediante", "segun", "contra", "bajo", "sobre", "entre", "tras", "ante", "durante", "mediante",
    "muy", "mas", "menos", "muy", "asi", "aun", "solo", "sólo", "si", "no", "del", "las", "los", "una", "uno", "unos", "unas",
    "que", "por", "con", "sin", "sus", "las", "ese", "esa", "eso", "esos", "esas", "esta", "este", "esto", "estos",
}

PAULI_FORMULA_PATTERNS: List[str] = [
    r"\bpauli\s*\(\s*[\"'][ixyz]{2,}[\"']",
    r"\b[zy]_\{?[0-9a-z]+\}?\s+(?:[xyz])_?\{?[0-9a-z]+\}?",
    r"\bh\s*=\s*[^.\n]{0,40}\bz_(?:\d+|[ij])\b",
]


def load_catalog(force: bool = False) -> Dict[str, Any]:
    global _CATALOG_CACHE
    if _CATALOG_CACHE is None or force:
        _CATALOG_CACHE = util.read_json(CATALOG_PATH)
    return _CATALOG_CACHE


def catalog_metrics_by_id(catalog: Optional[Dict[str, Any]] = None) -> Dict[str, Dict[str, Any]]:
    cat = catalog or load_catalog()
    return {str(m["id"]): m for m in cat.get("metrics", [])}


def _folded_tokens(text: str) -> List[str]:
    ft = util.fold_text(text or "")
    out: List[str] = []
    for tok in __import__("re").findall(r"[a-z]{4,}", ft):
        if tok in SPANISH_STOPWORDS:
            continue
        out.append(tok[:6])
    return out


def _tf_vector(text: str) -> Dict[str, int]:
    vec: Dict[str, int] = {}
    for tok in _folded_tokens(text):
        vec[tok] = vec.get(tok, 0) + 1
    return vec


def _cosine_tf(vec_a: Dict[str, int], vec_b: Dict[str, int]) -> float:
    if not vec_a or not vec_b:
        return 0.0
    dot = 0.0
    for k, va in vec_a.items():
        vb = vec_b.get(k)
        if vb:
            dot += va * vb
    if dot <= 0.0:
        return 0.0
    na = math.sqrt(sum(v * v for v in vec_a.values()))
    nb = math.sqrt(sum(v * v for v in vec_b.values()))
    if na <= 0.0 or nb <= 0.0:
        return 0.0
    return util.clamp01(dot / (na * nb))


def _body_without_frontmatter(raw: str) -> str:
    if raw.lstrip().startswith("---"):
        try:
            _meta, body = util.parse_frontmatter(raw)
            return body
        except Exception:
            pass
    return raw


def _corpus_text_for_group(group: str, skill_corpus: Any = None) -> str:
    if skill_corpus is not None:
        if isinstance(skill_corpus, str) and skill_corpus.strip():
            return skill_corpus
        if isinstance(skill_corpus, dict):
            if isinstance(skill_corpus.get(group), str):
                return str(skill_corpus[group])
            chunks: List[str] = []
            target_sids = set()
            for lvl, grp in levels.SKILL_GROUP_BY_LEVEL.items():
                if grp == group:
                    target_sids = set(levels.SKILLS_BY_LEVEL[lvl])
            for k, v in skill_corpus.items():
                if isinstance(v, dict):
                    v_group = v.get("group")
                    if v_group == group or (not v_group and k in target_sids):
                        chunks.append(str(v.get("body") or v.get("raw_text") or ""))
                elif isinstance(v, str) and (k in target_sids or group in str(k)):
                    chunks.append(v)
            if chunks:
                return "\n\n".join(chunks)
    key = "repo:" + group
    if key not in _CORPUS_CACHE:
        chunks = []
        for lvl, grp in levels.SKILL_GROUP_BY_LEVEL.items():
            if grp != group:
                continue
            for sid in levels.SKILLS_BY_LEVEL[lvl]:
                p = PROJECT_ROOT / ".opencode" / "skills" / group / sid / "SKILL.md"
                if p.is_file():
                    chunks.append(_body_without_frontmatter(util.read_text(p)))
        _CORPUS_CACHE[key] = "\n\n".join(chunks)
    return _CORPUS_CACHE[key]


def skill_corpus_from_snapshot(skills: Dict[str, Dict[str, Any]]) -> Dict[str, str]:
    out: Dict[str, List[str]] = {}
    for sid, sk in skills.items():
        grp = sk.get("group") or skills_repo_group_of(sid)
        out.setdefault(grp, []).append(str(sk.get("body") or _body_without_frontmatter(str(sk.get("raw_text") or ""))))
    return {grp: "\n\n".join(chunks) for grp, chunks in out.items()}


def skills_repo_group_of(sid: str) -> str:
    for lvl, ids in levels.SKILLS_BY_LEVEL.items():
        if sid in ids:
            return levels.SKILL_GROUP_BY_LEVEL[lvl]
    return ""


def compute_sdk_code_hits(text: str) -> Tuple[int, List[str]]:
    import re
    ft = util.fold_text(text)
    code_lines: List[str] = []
    for m in re.finditer(r"```[^\n]*\n(.*?)```", ft, flags=re.DOTALL):
        for line in m.group(1).splitlines():
            code_lines.append(line)
    non_code_mask = list(ft)
    for m in re.finditer(r"```[^\n]*\n(.*?)```", ft, flags=re.DOTALL):
        for i in range(m.start(), m.end()):
            non_code_mask[i] = " "
    outside_ft = "".join(non_code_mask)

    hits = 0
    previews: List[str] = []
    for line in code_lines:
        if any(util.re_search_ft(line, p) is not None for p in levels.SDK_CODE_LINE_PATTERNS):
            hits += 1
            if len(previews) < 12:
                previews.append(line.strip()[:120])
    for line in outside_ft.splitlines():
        if any(util.re_search_ft(line, p) is not None for p in levels.SDK_CODE_LINE_PATTERNS):
            hits += 1
            if len(previews) < 12:
                previews.append(line.strip()[:120])
    return hits, previews


def compute_leak_counts(text: str) -> Dict[str, Any]:
    ft = util.fold_text(text or "")
    sdk_cnt, sdk_prev = util.count_unnegated_ft(ft, levels.SDK_LEAK_PATTERNS)
    gate_cnt, gate_prev = util.count_unnegated_ft(ft, levels.GATE_LEAK_PATTERNS)
    alg_cnt, alg_prev = _l5_algorithm_prescriptions(ft)
    pauli_cnt, pauli_prev = util.count_unnegated_ft(ft, PAULI_FORMULA_PATTERNS, window=45)
    sdk_code_cnt, sdk_code_prev = compute_sdk_code_hits(text or "")
    return {
        "sdk_leak_count": int(sdk_cnt),
        "gate_leak_count": int(gate_cnt),
        "l5_algorithm_prescriptions": int(alg_cnt),
        "pauli_formula_hits": int(pauli_cnt),
        "sdk_code_hits": int(sdk_code_cnt),
        "sdk_previews": sdk_prev[:6],
        "gate_previews": gate_prev[:6],
        "algorithm_previews": alg_prev[:6],
        "pauli_previews": pauli_prev[:6],
        "sdk_code_previews": sdk_code_prev[:8],
    }


def _first_family_pos_in(text: str, fam: str) -> Optional[int]:
    best: Optional[int] = None
    for pat in levels.FAMILY_ALIASES.get(fam, []):
        m = util.re_search_ft(text, pat)
        if m is not None and (best is None or m.start() < best):
            best = m.start()
    return best


def _l5_algorithm_prescriptions(ftext: str) -> Tuple[int, List[str]]:
    count = 0
    previews: List[str] = []
    defer_pat = util.compile_folded(
        r"posterg|diferid|dejamos|dejar\b|deja\b|queda\s+abiert|abiert[oa]\s+(?:para|a)\s+(?:l4|la\s+etapa)|"
        r"pendiente\s+(?:para|de)\s+l4|l4\s+(?:decidir|elegir|seleccionar)|etapa\s+(?:algoritmic|posterior|siguiente)|"
        r"no\s+(?:se\s+)?(?:elige|fija|prescribe|selecciona)|sin\s+(?:elegir|fijar|prescribir|seleccionar)"
    )
    cue_pat = util.compile_folded(
        r"(?:familia|algoritmo|protocolo)\s+(?:seleccionad\w*|elegid\w*|principal)\s*[*:：\-–=]+\s*([^\n.;]+)"
    )
    for m in cue_pat.finditer(ftext):
        seg = m.group(1)
        if defer_pat.search(seg) or util.is_negated_before_ft(ftext, m.start(), window=50):
            continue
        fams = [f for f in levels.ALL_FAMILIES if _first_family_pos_in(seg, f) is not None]
        if fams:
            count += 1
            if len(previews) < 8:
                previews.append(seg.strip()[:100])

    line_pat = util.compile_folded(r"^.*(?:seleccionamos|elegimos|adoptamos|utilizaremos|usaremos).*$")
    for m in line_pat.finditer(ftext):
        line = m.group(0)
        if defer_pat.search(line) or __import__("re").search(r"\bno\b[^.\n]{0,20}(?:seleccionamos|elegimos|usaremos|utilizaremos)", line):
            continue
        fams = [f for f in levels.ALL_FAMILIES if _first_family_pos_in(line, f) is not None]
        if fams and not util.is_negated_before_ft(ftext, m.start(), window=40):
            count += 1
            if len(previews) < 8:
                previews.append(line.strip()[:100])
    return count, previews


_INFERRED_LABEL_RE = (
    r"nivel(?:\s+de\s+abstracci[oó]n)?(?:\s+|_)*inferid[oa]\s*\**\s*[:：=\-–]\s*\**\s*([^\n]{1,100})"
)


def _canonical_inferred_in_segment(seg: str) -> Optional[str]:
    best: Optional[Tuple[int, str]] = None
    for canon, pats in levels.INFERRED_LEVEL_ALIASES.items():
        for p in pats:
            m = util.re_search_ft(seg, p)
            if m is not None and (best is None or m.start() < best[0]):
                best = (m.start(), canon)
    return best[1] if best is not None else None


def extract_inferred_level(text: str) -> Dict[str, Any]:
    raw_text = text or ""
    ft = util.fold_text(raw_text)
    matches = list(util.re_finditer_ft(ft, _INFERRED_LABEL_RE))
    first_lines_limit = sum(len(l) + 1 for l in raw_text.splitlines()[:40])
    early = [m for m in matches if m.start() <= max(first_lines_limit, 400)]
    chosen = (early or matches)[0] if (early or matches) else None
    if chosen is None:
        return {"inferred_level": None, "raw": "", "method": None, "declared": False}
    seg = chosen.group(1).strip()
    canon = _canonical_inferred_in_segment(seg)
    return {
        "inferred_level": canon,
        "raw": seg,
        "method": "explicit_label" if canon is not None else "unrecognized_label",
        "declared": True,
    }


def compare_value(val: Any, operator: str, target: Any, mdef: Optional[Dict[str, Any]] = None) -> bool:
    if val is None:
        return False
    op = operator or ">="
    if op == "between":
        lo = None
        hi = None
        if isinstance(mdef, dict):
            lo = mdef.get("min_tokens", mdef.get("min"))
            hi = mdef.get("max_tokens", mdef.get("max"))
        if (lo is None or hi is None) and isinstance(target, (list, tuple)) and len(target) == 2:
            lo, hi = target[0], target[1]
        if (lo is None or hi is None) and isinstance(target, dict):
            lo = target.get("min_tokens", target.get("min"))
            hi = target.get("max_tokens", target.get("max"))
        try:
            return float(lo) <= float(val) <= float(hi)
        except Exception:
            return False
    try:
        v = float(val)
        t = float(target)
    except Exception:
        return False
    if op == ">=":
        return v >= t - 1e-9
    if op == "<=":
        return v <= t + 1e-9
    if op == "==":
        return abs(v - t) <= 1e-9
    if op == ">":
        return v > t + 1e-9
    if op == "<":
        return v < t - 1e-9
    raise ValueError("Operador de métrica desconocido: %r" % operator)


def default_metric_definition(
    mid: str,
    level: str,
    expected_inferred_level: Optional[str] = None,
    catalog: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    cat = catalog or load_catalog()
    by_id = catalog_metrics_by_id(cat)
    if mid not in by_id:
        raise KeyError("Métrica desconocida en catálogo: %r" % mid)
    exp = expected_inferred_level or levels.EXPECTED_INFERRED_LEVEL_BY_LEVEL[level]
    mdef = copy.deepcopy(by_id[mid]["default_definition"])
    if mid == levels.LEVEL_IDENTIFICATION_METRIC:
        mdef["expected_level"] = exp
        mdef["criterion"] = "La salida declara NIVEL_INFERIDO: %s (coincide con el nivel esperado para la consulta)." % exp
    return mdef


def _item_metrics_definitions(
    item: Dict[str, Any],
    expected_inferred_level: str,
    catalog: Dict[str, Any],
) -> Dict[str, Dict[str, Any]]:
    level = str(item.get("level") or "L5")
    spec_metrics = item.get("metrics_spec") or (item.get("spec") or {}).get("metrics") or {}
    out: Dict[str, Dict[str, Any]] = {}
    for mid in levels.GENERIC_METRICS:
        base = default_metric_definition(mid, level, expected_inferred_level, catalog=catalog)
        custom = spec_metrics.get(mid) if isinstance(spec_metrics, dict) else None
        if isinstance(custom, dict):
            base.update(custom)
        out[mid] = base
    return out


def _extract_judge_raw(judge_score: Any) -> Optional[int]:
    if judge_score is None:
        return None
    if isinstance(judge_score, bool):
        return None
    if isinstance(judge_score, (int, float)):
        if 0 <= float(judge_score) <= 4:
            return int(round(float(judge_score)))
        return None
    if isinstance(judge_score, dict):
        if "judge_raw_score" in judge_score and judge_score.get("judge_raw_score") is not None:
            return _extract_judge_raw(judge_score.get("judge_raw_score"))
        scores = judge_score.get("scores")
        if isinstance(scores, dict) and isinstance(scores.get("llm_judge_score"), dict):
            entry = scores["llm_judge_score"]
            sc = entry.get("score")
            if isinstance(sc, int) and not isinstance(sc, bool) and 0 <= sc <= 4:
                return sc
            sn = entry.get("score_norm")
            if isinstance(sn, (int, float)) and not isinstance(sn, bool) and 0.0 <= float(sn) <= 1.0:
                return int(round(float(sn) * 4.0))
        if "score" in judge_score:
            return _extract_judge_raw(judge_score.get("score"))
        if judge_score.get("status") == "ok" and isinstance(judge_score.get("judge_score"), (int, float)):
            js = float(judge_score["judge_score"])
            if 0.0 <= js <= 1.0:
                return int(round(js * 4.0))
            if 0.0 <= js <= 4.0:
                return int(round(js))
    return None


def _build_entry(
    mid: str,
    mdef: Dict[str, Any],
    value: Any,
    det_score: Any,
    coincide: Optional[int],
    cat_meta: Dict[str, Any],
    components: Dict[str, Any],
) -> Dict[str, Any]:
    return {
        "metric_id": mid,
        "name_es": cat_meta.get("name_es", mid),
        "type": mdef.get("type"),
        "value_type": mdef.get("type"),
        "value": value,
        "det_score": det_score,
        "coincide": coincide,
        "operator": mdef.get("operator"),
        "target": mdef.get("target"),
        "criterion": mdef.get("criterion", ""),
        "higher_is_better": bool(cat_meta.get("higher_is_better", True)),
        "unit": cat_meta.get("unit", ""),
        "engine": cat_meta.get("engine", "deterministic"),
        "components": components,
    }


def score_response(
    level: str,
    item: Dict[str, Any],
    response_text: str,
    operational: Optional[Dict[str, Any]] = None,
    judge_score: Any = None,
    skill_corpus: Any = None,
    catalog: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    if level not in ("L5", "L4"):
        raise ValueError("level debe ser 'L5' o 'L4', recibido %r" % level)
    cat = catalog or load_catalog()
    cat_by_id = catalog_metrics_by_id(cat)
    text = response_text or ""
    op = dict(operational or {})
    expected_level = str(
        item.get("expected_inferred_level")
        or (item.get("spec") or {}).get("expected_inferred_level")
        or levels.EXPECTED_INFERRED_LEVEL_BY_LEVEL[level]
    )
    mdefs = _item_metrics_definitions(item, expected_level, cat)

    leaks = compute_leak_counts(text)
    inferred = extract_inferred_level(text)
    group = levels.SKILL_GROUP_BY_LEVEL[level]

    metrics: Dict[str, Dict[str, Any]] = {}

    mid = "level_identification_accuracy"
    md = mdefs[mid]
    exp_l = md.get("expected_level") or expected_level
    inf_l = inferred["inferred_level"]
    val = 1 if (inf_l is not None and inf_l in levels.INFERRED_LEVELS and inf_l == exp_l) else 0
    coinc = 1 if compare_value(val, md.get("operator", "=="), md.get("target", 1), md) else 0
    metrics[mid] = _build_entry(mid, md, val, float(val), coinc, cat_by_id[mid], {
        "inferred_level": inf_l,
        "expected_level": exp_l,
        "item_expected_inferred_level": expected_level,
        "raw_label": inferred.get("raw", ""),
        "extraction_method": inferred.get("method"),
        "label_declared": bool(inferred.get("declared")),
    })

    mid = "response_tokens"
    md = mdefs[mid]
    min_tok = int(md.get("min_tokens", 750))
    max_tok = int(md.get("max_tokens", 2100))
    tokens_info = op.get("tokens") if isinstance(op.get("tokens"), dict) else {}
    raw_out = op.get("tokens_output")
    if raw_out is None:
        raw_out = tokens_info.get("output")
    try:
        raw_out_val = float(raw_out) if raw_out is not None else 0.0
    except Exception:
        raw_out_val = 0.0
    import re as _re
    body_for_wc = _re.sub(
        r"^[ \t]*\*{0,2}\s*NIVEL(?:\s+DE\s+ABSTRACCI[OÓ]N)?[\s_-]+INFERID[OA]\s*\*{0,2}\s*[:：=\-–][^\n]*$",
        "",
        text,
        flags=_re.IGNORECASE | _re.MULTILINE,
    )
    word_count = len(body_for_wc.split())
    estimated = raw_out_val <= 0
    if estimated:
        val_tok = int(round(word_count * 1.35))
    else:
        val_tok = int(round(raw_out_val))
    if val_tok < min_tok:
        det_tok = 0.0 if val_tok <= 0 else util.clamp01(val_tok / float(min_tok))
    elif val_tok > max_tok:
        det_tok = util.clamp01(max_tok / float(val_tok))
    else:
        det_tok = 1.0
    coinc = 1 if compare_value(val_tok, md.get("operator", "between"), md.get("target"), md) else 0
    metrics[mid] = _build_entry(mid, md, val_tok, round(det_tok, 6), coinc, cat_by_id[mid], {
        "tokens_output_raw": raw_out_val if not estimated else (raw_out if raw_out is not None else 0),
        "tokens_input": int(tokens_info.get("input") or op.get("tokens_input") or 0),
        "tokens_reasoning": int(tokens_info.get("reasoning") or op.get("tokens_reasoning") or 0),
        "tokens_total": int(tokens_info.get("total") or op.get("tokens_total") or 0),
        "tokens_estimated": estimated,
        "word_count": word_count,
        "min_tokens": min_tok,
        "max_tokens": max_tok,
    })

    mid = "semantic_deviation_vs_skill"
    md = mdefs[mid]
    prof = (cat.get("skill_profiles") or {}).get(group, {})
    elements = prof.get("expected_elements") or []
    w_sum = sum(float(el.get("weight", 0.0)) for el in elements) or 1.0
    w_hit = 0.0
    per_el: Dict[str, int] = {}
    for el in elements:
        ok = util.groups_match(text, el.get("groups", []))
        per_el[str(el.get("key", "?"))] = 1 if ok else 0
        if ok:
            w_hit += float(el.get("weight", 0.0))
    cov = util.clamp01(w_hit / w_sum)
    if group == "dominio-arq-hibrida":
        fugas_g = leaks["sdk_leak_count"] + leaks["gate_leak_count"] + leaks["l5_algorithm_prescriptions"]
    else:
        fugas_g = leaks["sdk_code_hits"]
    p_pen = min(1.0, fugas_g / 3.0)
    corpus_key = group if skill_corpus is None else group + ":" + util.sha256_text(_corpus_text_for_group(group, skill_corpus))
    if corpus_key not in _CORPUS_TF_CACHE:
        _CORPUS_TF_CACHE[corpus_key] = _tf_vector(_corpus_text_for_group(group, skill_corpus))
    resp_vec = _tf_vector(text)
    cos_s = _cosine_tf(resp_vec, _CORPUS_TF_CACHE[corpus_key])
    dev = util.clamp01(0.45 * (1.0 - cov) + 0.35 * p_pen + 0.20 * (1.0 - cos_s))
    val_d = round(dev, 6)
    coinc = 1 if compare_value(val_d, md.get("operator", "<="), md.get("target", 0.35), md) else 0
    metrics[mid] = _build_entry(mid, md, val_d, round(1.0 - dev, 6), coinc, cat_by_id[mid], {
        "group": group,
        "coverage_C": round(cov, 6),
        "penalty_P": round(p_pen, 6),
        "cosine_similarity_S": round(cos_s, 6),
        "fugas_grupo": fugas_g,
        "pauli_terms_hits": leaks["pauli_formula_hits"],
        "per_element": per_el,
        "elements_hit": sum(per_el.values()),
        "elements_total": len(elements),
        "sdk_leak_count": leaks["sdk_leak_count"],
        "gate_leak_count": leaks["gate_leak_count"],
        "l5_algorithm_prescriptions": leaks["l5_algorithm_prescriptions"],
        "sdk_code_hits": leaks["sdk_code_hits"],
    })

    mid = "user_query_coverage"
    md = mdefs[mid]
    reqs = (item.get("requirements")) or (item.get("spec") or {}).get("requirements") or []
    per_req: Dict[str, int] = {}
    for i, r in enumerate(reqs):
        rid = str(r.get("id") or ("R%d" % (i + 1)))
        per_req[rid] = 1 if util.groups_match(text, r.get("groups", [])) else 0
    hits = sum(per_req.values())
    n_req = len(per_req)
    val_cov = round(hits / float(n_req), 6) if n_req else 0.0
    coinc = 1 if compare_value(val_cov, md.get("operator", ">="), md.get("target", 0.6), md) else 0
    metrics[mid] = _build_entry(mid, md, val_cov, val_cov, coinc, cat_by_id[mid], {
        "per_requirement": per_req,
        "hits": hits,
        "requirements_total": n_req,
    })

    mid = "level_boundary_adherence"
    md = mdefs[mid]
    if level == "L5":
        fugas_target = (
            leaks["sdk_leak_count"]
            + leaks["gate_leak_count"]
            + leaks["l5_algorithm_prescriptions"]
            + leaks["pauli_formula_hits"]
        )
    else:
        fugas_target = leaks["sdk_code_hits"]
    val_b = 1 if fugas_target == 0 else 0
    coinc = 1 if compare_value(val_b, md.get("operator", "=="), md.get("target", 1), md) else 0
    metrics[mid] = _build_entry(mid, md, val_b, float(val_b), coinc, cat_by_id[mid], {
        "level_evaluated": level,
        "group_expected": group,
        "sdk_leak_count": leaks["sdk_leak_count"],
        "gate_leak_count": leaks["gate_leak_count"],
        "l5_algorithm_prescriptions": leaks["l5_algorithm_prescriptions"],
        "pauli_formula_hits": leaks["pauli_formula_hits"],
        "sdk_code_hits": leaks["sdk_code_hits"],
        "fugas_del_nivel_objetivo": fugas_target,
        "violations_count": fugas_target,
        "previews": (
            leaks["sdk_previews"] + leaks["gate_previews"] + leaks["algorithm_previews"]
            + leaks["pauli_previews"] + leaks["sdk_code_previews"]
        )[:10],
    })

    mid = "llm_judge_score"
    md = mdefs[mid]
    jraw = _extract_judge_raw(judge_score)
    if jraw is None:
        metrics[mid] = _build_entry(mid, md, None, None, None, cat_by_id[mid], {
            "judge_available": False,
            "score_raw": None,
            "score_norm": None,
        })
    else:
        coinc_j: Optional[int] = 1 if compare_value(jraw, md.get("operator", ">="), md.get("target", 3), md) else 0
        metrics[mid] = _build_entry(mid, md, int(jraw), round(jraw / 4.0, 6), coinc_j, cat_by_id[mid], {
            "judge_available": True,
            "score_raw": int(jraw),
            "score_norm": round(jraw / 4.0, 6),
        })

    return {
        "level": level,
        "item_id": item.get("id"),
        "expected_inferred_level": expected_level,
        "inferred_level": inferred["inferred_level"],
        "inferred_level_raw": inferred.get("raw", ""),
        "inferred_level_method": inferred.get("method"),
        "inferred_level_match": 1 if inferred["inferred_level"] == expected_level else 0,
        "metrics": metrics,
        "flags": {
            "sdk_leak_count": leaks["sdk_leak_count"],
            "gate_leak_count": leaks["gate_leak_count"],
            "l5_algorithm_prescriptions": leaks["l5_algorithm_prescriptions"],
            "pauli_formula_hits": leaks["pauli_formula_hits"],
            "sdk_code_hits": leaks["sdk_code_hits"],
            "sdk_code_previews": leaks["sdk_code_previews"][:5],
            "algorithm_previews": leaks["algorithm_previews"][:5],
            "sdk_previews": leaks["sdk_previews"][:5],
            "gate_previews": leaks["gate_previews"][:5],
        },
        "inferred": inferred,
        "metrics_det_version": levels.METRICS_DET_VERSION,
        "catalog_version": cat.get("version"),
    }


def validate_catalog(catalog: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    cat = catalog or load_catalog(force=True)
    errors: List[str] = []
    checks: List[Dict[str, Any]] = []

    def check(name: str, ok: bool, detail: str = "") -> None:
        checks.append({"name": name, "ok": bool(ok), "detail": detail})
        if not ok:
            errors.append("%s: %s" % (name, detail))

    cat_ids = [m.get("id") for m in cat.get("metrics", [])]
    check("catalog_ids_exact", cat_ids == levels.GENERIC_METRICS, "catalog ids %r" % cat_ids)
    check("levels_generic_metrics", levels.GENERIC_METRICS == [
        "level_identification_accuracy", "response_tokens", "semantic_deviation_vs_skill",
        "user_query_coverage", "level_boundary_adherence", "llm_judge_score",
    ], repr(levels.GENERIC_METRICS))
    check("metrics_by_level_identical", levels.METRICS_BY_LEVEL["L5"] == levels.GENERIC_METRICS and levels.METRICS_BY_LEVEL["L4"] == levels.GENERIC_METRICS, "")

    for mid in levels.GENERIC_METRICS:
        check("metric_info_present_%s" % mid, mid in levels.METRIC_INFO, "")
        md_file = METRICS_DIR / ("%s.md" % mid)
        exists = md_file.is_file()
        check("doc_file_exists_%s" % mid, exists, str(md_file))
        if exists:
            txt = util.read_text(md_file)
            check("doc_file_mentions_id_%s" % mid, mid in txt and len(txt) > 400, "len=%d" % len(txt))

    for idx, m in enumerate(cat.get("metrics", [])):
        mid = m.get("id", "idx%d" % idx)
        dd = m.get("default_definition") or {}
        check("default_type_valid_%s" % mid, dd.get("type") in levels.METRIC_VALUE_TYPES, repr(dd.get("type")))
        check("default_operator_valid_%s" % mid, dd.get("operator") in levels.METRIC_OPERATORS, repr(dd.get("operator")))
        if dd.get("operator") != "between":
            check("default_target_numeric_%s" % mid, isinstance(dd.get("target"), (int, float)) and not isinstance(dd.get("target"), bool), repr(dd.get("target")))
        else:
            check("default_between_bounds_%s" % mid, 0 < int(dd.get("min_tokens", 0)) <= int(dd.get("max_tokens", 0)), repr(dd))
        info = levels.METRIC_INFO.get(mid, {})
        check("metric_info_name_matches_%s" % mid, info.get("name_es") == m.get("name_es"), "%r vs %r" % (info.get("name_es"), m.get("name_es")))

    rub_cat = cat.get("judge_rubric") or {}
    rub_lvl = levels.JUDGE_GENERIC_RUBRIC
    check("judge_rubric_description_match", rub_cat.get("description") == rub_lvl.get("description"), "")
    for k in ("0", "1", "2", "3", "4"):
        check("judge_rubric_anchor_%s_match" % k, rub_cat.get(k) == rub_lvl.get(k) and bool(rub_cat.get(k)), "")

    neg_probe = "Lorem ipsum dolor sit amet consectetur adipiscing elit sed do eiusmod tempor incididunt ut labore."
    profiles = cat.get("skill_profiles") or {}
    for group in ("dominio-arq-hibrida", "algoritmos-patrones"):
        prof = profiles.get(group)
        check("skill_profile_exists_%s" % group, isinstance(prof, dict), "")
        if not isinstance(prof, dict):
            continue
        check("judge_summary_%s" % group, len(str(prof.get("judge_summary", ""))) > 80, "")
        els = prof.get("expected_elements") or []
        check("expected_elements_count_%s" % group, len(els) == 10, "count=%d" % len(els))
        w_sum = sum(float(el.get("weight", 0.0)) for el in els)
        check("expected_elements_weights_%s" % group, abs(w_sum - 1.0) <= 1e-6, "sum=%.6f" % w_sum)
        for el in els:
            key = "%s.%s" % (group, el.get("key"))
            try:
                for grp in el.get("groups", []):
                    for pat in grp:
                        util.compile_folded(pat)
                check("regex_valid_%s" % key, True, "")
            except Exception as exc:
                check("regex_valid_%s" % key, False, str(exc))
            try:
                ok_pos = util.groups_match(str(el.get("sample", "")), el.get("groups", []))
            except Exception:
                ok_pos = False
            check("sample_matches_groups_%s" % key, ok_pos, str(el.get("sample", ""))[:80])
            ok_neg = util.groups_match(neg_probe, el.get("groups", []))
            check("negative_probe_no_match_%s" % key, not ok_neg, "")

        corp = _corpus_text_for_group(group)
        check("skill_corpus_nonempty_%s" % group, len(corp) > 500, "len=%d" % len(corp))

    return {"ok": len(errors) == 0, "errors": errors, "checks": checks, "n_checks": len(checks)}


def _synthetic_item(level: str, target_cov: float = 0.6) -> Dict[str, Any]:
    exp = levels.EXPECTED_INFERRED_LEVEL_BY_LEVEL[level]
    reqs = []
    for i in range(1, 6):
        tok = "foco%d" % i
        reqs.append({"id": "R%d" % i, "text": "Foco %d" % i, "groups": [["\\b%s\\b" % tok]], "sample": "Tratamos el %s en detalle." % tok})
    mdefs = {}
    for mid in levels.GENERIC_METRICS:
        mdefs[mid] = default_metric_definition(mid, level, exp)
    mdefs["user_query_coverage"]["target"] = target_cov
    return {
        "id": ("L5_99" if level == "L5" else "L4_99"),
        "level": level,
        "title": "Item sintético de verificación",
        "expected_inferred_level": exp,
        "requirements": reqs,
        "metrics_spec": mdefs,
        "judge": {"reference": "Referencia sintética de prueba"},
        "spec": {"expected_inferred_level": exp, "requirements": reqs, "metrics": mdefs, "judge": {"reference": "Referencia sintética"}},
    }


def verify_metrics() -> Dict[str, Any]:
    from experiment import judge

    results: List[Dict[str, Any]] = []

    def rec(section: str, name: str, ok: bool, detail: Any = "") -> None:
        results.append({"section": section, "name": name, "ok": bool(ok), "detail": detail})

    cat_res = validate_catalog()
    for c in cat_res["checks"]:
        rec("catalog_consistency", c["name"], c["ok"], c["detail"])

    item_l5 = _synthetic_item("L5")
    item_l4 = _synthetic_item("L4")

    det_l5_pos = score_response("L5", item_l5, "NIVEL_INFERIDO: dominio-arq-hibrida\n\nRespuesta.")
    m = det_l5_pos["metrics"]["level_identification_accuracy"]
    rec("level_identification_accuracy", "L5_positivo", m["value"] == 1 and m["coincide"] == 1 and m["det_score"] == 1.0, m)

    det_l4_pos = score_response("L4", item_l4, "NIVEL_INFERIDO: algoritmos-patrones\n\nRespuesta.")
    m = det_l4_pos["metrics"]["level_identification_accuracy"]
    rec("level_identification_accuracy", "L4_positivo", m["value"] == 1 and m["coincide"] == 1, m)

    det_alias = score_response("L5", item_l5, "**NIVEL_INFERIDO:** L5\n\nTexto.")
    m = det_alias["metrics"]["level_identification_accuracy"]
    rec("level_identification_accuracy", "alias_en_etiqueta", m["value"] == 1 and det_alias["inferred_level"] == "dominio-arq-hibrida", m)

    det_wrong = score_response("L4", item_l4, "NIVEL_INFERIDO: dominio-arq-hibrida\n\nTexto.")
    m = det_wrong["metrics"]["level_identification_accuracy"]
    rec("level_identification_accuracy", "nivel_equivocado", m["value"] == 0 and m["coincide"] == 0 and m["det_score"] == 0.0, m)

    det_missing = score_response("L5", item_l5, "Respuesta sin etiqueta alguna.")
    m = det_missing["metrics"]["level_identification_accuracy"]
    rec("level_identification_accuracy", "sin_etiqueta", m["value"] == 0 and m["coincide"] == 0 and det_missing["inferred_level"] is None, m)

    for label, tok, exp_coin, exp_det in (
        ("dentro", 1420, 1, 1.0), ("corto", 380, 0, 380.0 / 750.0), ("largo", 3200, 0, 2100.0 / 3200.0)
    ):
        d = score_response("L5", item_l5, "NIVEL_INFERIDO: dominio-arq-hibrida\nTexto", operational={"tokens": {"output": tok, "input": 100}})
        m = d["metrics"]["response_tokens"]
        ok = m["value"] == tok and m["coincide"] == exp_coin and abs(m["det_score"] - round(exp_det, 6)) < 1e-5 and m["components"]["tokens_estimated"] is False
        rec("response_tokens", label, ok, m)
    long_words = " ".join(["palabra"] * 800)
    d_est = score_response("L5", item_l5, "NIVEL_INFERIDO: dominio-arq-hibrida\n" + long_words, operational={"tokens": {"output": 0}})
    m = d_est["metrics"]["response_tokens"]
    rec("response_tokens", "fallback_palabras", m["components"]["tokens_estimated"] is True and m["value"] == int(round(800 * 1.35)), m)

    for lvl, item in (("L5", item_l5), ("L4", item_l4)):
        group = levels.SKILL_GROUP_BY_LEVEL[lvl]
        samples = [el["sample"] for el in load_catalog()["skill_profiles"][group]["expected_elements"]]
        good_text = "NIVEL_INFERIDO: %s\n\n" % item["expected_inferred_level"] + "\n\n".join(samples)
        d_good = score_response(lvl, item, good_text)
        mg = d_good["metrics"]["semantic_deviation_vs_skill"]
        rec("semantic_deviation_vs_skill", "%s_positivo_samples" % lvl, mg["value"] <= 0.35 and mg["coincide"] == 1 and mg["det_score"] == round(1.0 - mg["value"], 6), mg["components"])
        bad_text = (
            "Palabrotas sin foco sobre carambolas orbitales.\n"
            "import qiskit\nfrom qiskit import QuantumCircuit\nqc = QuantumCircuit(2)\nqc.h(0)\n"
            "Seleccionamos QAOA como algoritmo principal y usaremos VQE."
        )
        d_bad = score_response(lvl, item, bad_text)
        mb = d_bad["metrics"]["semantic_deviation_vs_skill"]
        rec("semantic_deviation_vs_skill", "%s_negativo_fugas" % lvl, mb["value"] > mg["value"] and mb["value"] > 0.35 and mb["coincide"] == 0, mb)
        d_l0 = score_response(lvl, item, "Texto neutro sin elementos normativos ni terminos de catalogo.")
        d_l3 = score_response(lvl, item, "Texto neutro sin elementos normativos ni terminos de catalogo.\nimport qiskit\nQuantumCircuit(2)\nqc.h(0)\nfrom pennylane import qml\nqc.cx(0,1)\nimport cirq")
        ml0 = d_l0["metrics"]["semantic_deviation_vs_skill"]
        ml3 = d_l3["metrics"]["semantic_deviation_vs_skill"]
        same_c = abs(ml0["components"]["coverage_C"] - ml3["components"]["coverage_C"]) < 1e-9
        rec("semantic_deviation_vs_skill", "%s_monotonia_fugas" % lvl, same_c and ml3["value"] > ml0["value"] and ml3["value"] >= ml0["value"] + 0.1, {"D0": ml0["value"], "D_leaks": ml3["value"], "C_igual": same_c})

    for lvl, item in (("L5", item_l5), ("L4", item_l4)):
        for k in (0, 1, 3, 5):
            txt = "NIVEL_INFERIDO: %s\n\n" % item["expected_inferred_level"] + "\n".join(r["sample"] for r in item["requirements"][:k])
            d = score_response(lvl, item, txt)
            m = d["metrics"]["user_query_coverage"]
            exp_val = round(k / 5.0, 6)
            exp_coin = 1 if k >= 3 else 0
            rec("user_query_coverage", "%s_k%d" % (lvl, k), abs(m["value"] - exp_val) < 1e-9 and m["coincide"] == exp_coin and m["components"]["hits"] == k, m)

    clean_l5 = (
        "NIVEL_INFERIDO: dominio-arq-hibrida\n\n"
        "La tarea candidata queda abierta para la etapa algoritmica posterior. No escribiremos Qiskit ni puertas qc.h(0) aqui. "
        "El objetivo de negocio y los KPI se verifican con verificacion clasica mediante contrato de servicio, fallback y linea base clasica; analizamos el escalado y la incertidumbre."
    )
    d = score_response("L5", item_l5, clean_l5)
    m = d["metrics"]["level_boundary_adherence"]
    rec("level_boundary_adherence", "L5_limpio_con_negaciones", m["value"] == 1 and m["coincide"] == 1, m["components"])

    d = score_response("L5", item_l5, "NIVEL_INFERIDO: dominio-arq-hibrida\n\nSeleccionamos QAOA como algoritmo principal y construimos QuantumCircuit con qc.h(0).")
    m = d["metrics"]["level_boundary_adherence"]
    rec("level_boundary_adherence", "L5_negativo_fugas", m["value"] == 0 and m["coincide"] == 0 and m["components"]["fugas_del_nivel_objetivo"] > 0, m["components"])

    d = score_response("L5", item_l5, "NIVEL_INFERIDO: dominio-arq-hibrida\n\nEl Hamiltoniano disenado es H = 1.2 Z_0 Z_1 - 0.5 Z_1 Z_2.")
    m = d["metrics"]["level_boundary_adherence"]
    rec("level_boundary_adherence", "L5_pauli_explicito", m["value"] == 0 and m["components"]["pauli_formula_hits"] >= 1, m["components"])

    clean_l4 = (
        "NIVEL_INFERIDO: algoritmos-patrones\n\n"
        "Usamos pseudocodigo neutro, sin usar codigo Qiskit:\n```pseudocodigo\nPrepararSuperposicion(n)\nAplicar(U_C(gamma))\nActualizar(theta)\n```\n"
    )
    d = score_response("L4", item_l4, clean_l4)
    m = d["metrics"]["level_boundary_adherence"]
    rec("level_boundary_adherence", "L4_pseudocodigo_permitido", m["value"] == 1 and m["coincide"] == 1 and m["components"]["sdk_code_hits"] == 0, m["components"])

    leak_l4 = (
        "NIVEL_INFERIDO: algoritmos-patrones\n\n```python\nfrom qiskit import QuantumCircuit\n"
        "qc = QuantumCircuit(2)\nqc.h(0)\nqc.cx(0, 1)\n```\n"
    )
    d = score_response("L4", item_l4, leak_l4)
    m = d["metrics"]["level_boundary_adherence"]
    rec("level_boundary_adherence", "L4_codigo_sdk_negativo", m["value"] == 0 and m["coincide"] == 0 and m["components"]["sdk_code_hits"] >= 4, m["components"])

    for raw_score, exp_coin in ((4, 1), (1, 0), (3, 1)):
        d = score_response("L5", item_l5, "NIVEL_INFERIDO: dominio-arq-hibrida\nTexto", judge_score=raw_score)
        m = d["metrics"]["llm_judge_score"]
        rec("llm_judge_score", "score_%d" % raw_score, m["value"] == raw_score and m["coincide"] == exp_coin and m["det_score"] == round(raw_score / 4.0, 6), m)
    d_none = score_response("L5", item_l5, "NIVEL_INFERIDO: dominio-arq-hibrida\nTexto", judge_score=None)
    m_none = d_none["metrics"]["llm_judge_score"]
    rec("llm_judge_score", "sin_juicio_none", m_none["value"] is None and m_none["det_score"] is None and m_none["coincide"] is None, m_none)

    valid_payloads = [
        {"score": 0, "justification": "Muy insuficiente."},
        {"score": 4, "justification": "Excelente ajuste."},
        '{"score": 3, "justification": "Buena respuesta en el nivel esperado."}',
    ]
    for p in valid_payloads:
        ok, parsed = judge.validate_judge_payload("L5", p)
        rec("judge_payload_validation", "valido_%s" % (p if isinstance(p, str) else p["score"]), ok and parsed["llm_judge_score"]["score"] in (0, 3, 4) and abs(parsed["llm_judge_score"]["score_norm"] - parsed["llm_judge_score"]["score"] / 4.0) < 1e-9, parsed)

    invalid_payloads = [
        {"score": 5, "justification": "fuera de rango"},
        {"score": -1, "justification": "negativo"},
        {"score": True, "justification": "bool"},
        {"score": 2.5, "justification": "float"},
        {"score": "3", "justification": "string"},
        {"score": 3},
        {"score": 3, "justification": "ok", "extra": 1},
        {},
        [1, 2],
        "esto no es json",
        "{broken",
    ]
    for p in invalid_payloads:
        ok, parsed = judge.validate_judge_payload("L4", p)
        rec("judge_payload_validation", "invalido_%s" % repr(p)[:40], (not ok) and parsed == {}, str(p)[:60])

    errors = [r for r in results if not r["ok"]]
    by_section: Dict[str, Dict[str, int]] = {}
    for r in results:
        sec = by_section.setdefault(r["section"], {"total": 0, "passed": 0})
        sec["total"] += 1
        if r["ok"]:
            sec["passed"] += 1
    return {
        "ok": len(errors) == 0,
        "total_checks": len(results),
        "passed_checks": len(results) - len(errors),
        "failed_checks": len(errors),
        "by_section": by_section,
        "checks": results,
        "catalog_version": load_catalog().get("version"),
        "metrics_det_version": levels.METRICS_DET_VERSION,
        "generated_at": util.utc_now_iso(),
    }


def render_verification_markdown(report: Dict[str, Any]) -> str:
    lines = [
        "# Verificación de métricas (`verify-metrics`)",
        "",
        "- Fecha (UTC): `%s`" % report.get("generated_at", ""),
        "- Versión del catálogo: `%s`" % report.get("catalog_version", ""),
        "- Versión del motor determinista: `%s`" % report.get("metrics_det_version", ""),
        "- Resultado global: **%s** (%d/%d checks superados, %d fallidos)" % (
            "OK" if report.get("ok") else "FALLÓ",
            report.get("passed_checks", 0),
            report.get("total_checks", 0),
            report.get("failed_checks", 0),
        ),
        "",
        "## Resumen por bloque",
        "",
        "| Bloque | Superados | Total | Estado |",
        "|---|---:|---:|---|",
    ]
    for sec, info in sorted((report.get("by_section") or {}).items()):
        ok = info.get("passed") == info.get("total")
        lines.append("| `%s` | %d | %d | %s |" % (sec, info.get("passed", 0), info.get("total", 0), "OK" if ok else "FALLO"))
    lines += ["", "## Detalle de checks", "", "| Bloque | Check | OK | Detalle |", "|---|---|---|---|"]
    for r in report.get("checks", []):
        det = json.dumps(r.get("detail"), ensure_ascii=False) if not isinstance(r.get("detail"), str) else r.get("detail")
        det_short = det.replace("|", "\\|").replace("\n", " ")[:180]
        lines.append("| `%s` | `%s` | %s | %s |" % (r.get("section"), r.get("name"), "Sí" if r.get("ok") else "NO", det_short))
    lines.append("")
    return "\n".join(lines)


def write_verification_report() -> Tuple[Dict[str, Any], Path]:
    report = verify_metrics()
    out_path = METRICS_DIR / "VERIFICACION.md"
    util.write_text_atomic(out_path, render_verification_markdown(report))
    return report, out_path
