from __future__ import annotations

from pathlib import Path
from typing import Any, Dict, Iterator, List, Optional, Sequence, Tuple

from experiment import PROJECT_ROOT
from experiment import levels, metrics_det
from experiment import util

USER_INTERACTION_DIR = PROJECT_ROOT / "user_interaction"

USER_MESSAGE_MARKERS = ("<!-- USER_MESSAGE_START -->", "<!-- USER_MESSAGE_END -->")
L4_CONTEXT_MARKERS = ("<!-- L4_CONTEXT_START -->", "<!-- L4_CONTEXT_END -->")

FORBIDDEN_IN_USER_MESSAGE_PATTERNS = [
    r"\bdominio-arq-hibrida\b",
    r"\balgoritmos-patrones\b",
    r"\bnivel-inferido\b",
    r"\bnivel_inferido\b",
    r"\bl5\b",
    r"\bl4\b",
]


def level_group_name(level: str) -> str:
    if level not in levels.SKILL_GROUP_BY_LEVEL:
        raise ValueError("Nivel no válido: %r" % level)
    return levels.SKILL_GROUP_BY_LEVEL[level]


def level_dir(level: str, directory: Path = USER_INTERACTION_DIR) -> Path:
    return Path(directory) / level_group_name(level)


def normalize_item_id(raw: str, level: str) -> str:
    s = str(raw).strip().upper()
    for pref in ("L5_", "L4_"):
        if s.startswith(pref):
            suffix = s[len(pref):]
            digits = suffix.split("-")[0]
            if digits.isdigit():
                return "%s_%02d" % (pref[:-1], int(digits))
    digits = s.split("-")[0]
    if digits.isdigit():
        return "%s_%02d" % (level, int(digits))
    return s


def build_context_prefix(level: str, item: Dict[str, Any]) -> str:
    if level not in ("L5", "L4"):
        raise ValueError("Unsupported level %r" % level)
    return levels.STAGE_PREFIX_COMMON


def build_full_prompt(level: str, item: Dict[str, Any]) -> str:
    return build_context_prefix(level, item) + "\n\n=== CONSULTA DEL USUARIO ===\n" + item["user_message"]


def parse_item_file(path: Path) -> Dict[str, Any]:
    path = Path(path)
    raw = util.read_text(path)
    meta, _body = util.parse_frontmatter(raw)
    md_meta = meta.get("metadata") if isinstance(meta.get("metadata"), dict) else {}
    user_message = util.extract_marked_block(raw, USER_MESSAGE_MARKERS[0], USER_MESSAGE_MARKERS[1])
    l4_context = util.extract_marked_block(raw, L4_CONTEXT_MARKERS[0], L4_CONTEXT_MARKERS[1])
    spec = util.extract_spec_json(raw)
    item_id = str(meta.get("id") or md_meta.get("id") or spec.get("id") or path.stem)
    lvl = str(meta.get("level") or md_meta.get("abstraction_level") or item_id.split("_")[0])
    grp = str(md_meta.get("group") or levels.SKILL_GROUP_BY_LEVEL.get(lvl, ""))
    primary_skill = str(md_meta.get("primary_skill") or spec.get("primary_skill") or "")
    category = str(meta.get("category") or md_meta.get("category") or "")
    persona = str(meta.get("persona") or md_meta.get("persona") or "")
    persona_label = str(meta.get("persona_label") or md_meta.get("persona_label") or persona)
    stress_focus = str(meta.get("stress_focus") or md_meta.get("stress_focus") or "")
    title = str(meta.get("title") or spec.get("title") or item_id)
    return {
        "id": item_id,
        "level": lvl,
        "group": grp,
        "name": str(meta.get("name") or path.stem),
        "logical_id": str(md_meta.get("logical_id") or ""),
        "primary_skill": primary_skill,
        "path": str(path),
        "file_name": path.name,
        "sha256": util.sha256_text(raw),
        "title": title,
        "category": category,
        "persona": persona,
        "persona_label": persona_label,
        "stress_focus": stress_focus,
        "user_message": user_message,
        "l4_context": l4_context,
        "spec": spec,
        "requirements": spec.get("requirements", []),
        "handoff_invariants": spec.get("handoff_invariants", []),
        "judge": spec.get("judge", {}),
        "metrics_spec": spec.get("metrics", {}),
        "expected_inferred_level": str(spec.get("expected_inferred_level") or levels.EXPECTED_INFERRED_LEVEL_BY_LEVEL.get(lvl, "")),
    }


def _load_items_for_level(
    level: str,
    directory: Path,
    item_ids: Optional[Sequence[str]] = None,
) -> List[Dict[str, Any]]:
    level = level.upper()
    base = level_dir(level, directory)
    if not base.is_dir():
        raise FileNotFoundError("No existe el directorio de interacciones %s" % base)
    found_paths = sorted(base.glob("*.md"), key=lambda p: p.name)
    parsed = [parse_item_file(p) for p in found_paths]
    if item_ids is None:
        parsed.sort(key=lambda it: it["id"])
        return parsed
    norm_ids = [normalize_item_id(s, level) for s in item_ids if str(s).strip()]
    by_id = {it["id"]: it for it in parsed}
    by_stem = {Path(it["path"]).stem.lower(): it for it in parsed}
    out: List[Dict[str, Any]] = []
    seen = set()
    for raw_s, nid in zip([s for s in item_ids if str(s).strip()], norm_ids):
        it = by_id.get(nid) or by_stem.get(str(raw_s).strip().lower())
        if it is None:
            raise FileNotFoundError("Item %s (normalizado %s) no encontrado en %s" % (raw_s, nid, base))
        if it["id"] not in seen:
            seen.add(it["id"])
            out.append(it)
    return out


def load_items(
    item_ids: Optional[Sequence[str]] = None,
    level: Optional[str] = None,
    directory: Path = USER_INTERACTION_DIR,
) -> List[Dict[str, Any]]:
    directory = Path(directory)
    if level is not None and level.upper() in ("L5", "L4"):
        return _load_items_for_level(level.upper(), directory, item_ids=item_ids)
    if level is not None and str(level).lower() in ("both", "all"):
        lvl_list = ["L5", "L4"]
    elif level is None:
        if item_ids is None:
            lvl_list = ["L5", "L4"]
        else:
            lvl_set = set()
            for s in item_ids:
                su = str(s).strip().upper()
                if su.startswith("L5"):
                    lvl_set.add("L5")
                elif su.startswith("L4"):
                    lvl_set.add("L4")
            lvl_list = sorted(lvl_set) if lvl_set else ["L5", "L4"]
    else:
        raise ValueError("level debe ser 'L5', 'L4' o 'both'")

    out: List[Dict[str, Any]] = []
    for lvl in lvl_list:
        ids_sub = None
        if item_ids is not None:
            ids_sub = [s for s in item_ids if str(s).strip().upper().startswith(lvl)]
        out.extend(_load_items_for_level(lvl, directory, item_ids=ids_sub))
    out.sort(key=lambda it: it["id"])
    return out


def _iter_group_lists(node: Any, path: str = "groups") -> Iterator[Tuple[str, Sequence[Sequence[str]]]]:
    if isinstance(node, dict):
        for k, v in node.items():
            sub = "%s.%s" % (path, k)
            if k == "groups" and isinstance(v, list):
                yield sub, v
            else:
                for x in _iter_group_lists(v, sub):
                    yield x
    elif isinstance(node, list):
        for i, v in enumerate(node):
            for x in _iter_group_lists(v, "%s[%d]" % (path, i)):
                yield x


def collect_spec_regexes(spec: Dict[str, Any]) -> List[Tuple[str, str]]:
    out: List[Tuple[str, str]] = []
    for label, grp in _iter_group_lists(spec, "spec"):
        for gi, grp_inner in enumerate(grp):
            if not isinstance(grp_inner, list) or not grp_inner:
                raise ValueError("Empty CNF group at %s[%d]" % (label, gi))
            for p in grp_inner:
                if not isinstance(p, str) or not p:
                    raise ValueError("Non-string pattern at %s[%d]" % (label, gi))
                out.append((label, p))
    return out


def _validate_metric_defs(
    iid: str,
    level: str,
    exp_inferred: str,
    mspec: Any,
    errors: List[str],
) -> None:
    if not isinstance(mspec, dict):
        errors.append("%s: spec.metrics debe ser un objeto con las 6 métricas genéricas" % iid)
        return
    expected_keys = set(levels.GENERIC_METRICS)
    got_keys = set(mspec.keys())
    if got_keys != expected_keys:
        errors.append("%s: spec.metrics keys %r != las 6 métricas genéricas %r" % (iid, sorted(got_keys), sorted(expected_keys)))
    cat_by_id = metrics_det.catalog_metrics_by_id()
    for mid in levels.GENERIC_METRICS:
        md = mspec.get(mid)
        if not isinstance(md, dict):
            errors.append("%s: spec.metrics missing metric %s" % (iid, mid))
            continue
        mtype = md.get("type")
        op = md.get("operator")
        target = md.get("target")
        cat_m = cat_by_id.get(mid, {})
        exp_type = cat_m.get("value_type")
        if mtype not in levels.METRIC_VALUE_TYPES:
            errors.append("%s: metric %s invalid type %r" % (iid, mid, mtype))
        if exp_type and mtype != exp_type:
            errors.append("%s: metric %s type %r != tipo nativo del catálogo %r" % (iid, mid, mtype, exp_type))
        if op not in levels.METRIC_OPERATORS:
            errors.append("%s: metric %s invalid operator %r" % (iid, mid, op))
        if mid == "response_tokens":
            mn = md.get("min_tokens")
            mx = md.get("max_tokens")
            if op != "between":
                errors.append("%s: response_tokens debe usar operator 'between'" % iid)
            if isinstance(mn, bool) or not isinstance(mn, int) or mn <= 0:
                errors.append("%s: response_tokens min_tokens inválido %r" % (iid, mn))
            if isinstance(mx, bool) or not isinstance(mx, int) or mx <= 0:
                errors.append("%s: response_tokens max_tokens inválido %r" % (iid, mx))
            if isinstance(mn, int) and isinstance(mx, int) and mn > mx:
                errors.append("%s: response_tokens min_tokens > max_tokens (%r > %r)" % (iid, mn, mx))
        elif isinstance(target, bool) or not isinstance(target, (int, float)):
            errors.append("%s: metric %s target must be numeric, got %r" % (iid, mid, target))
        else:
            if mtype == "ordinal":
                if not (0 <= float(target) <= levels.ORDINAL_SCALE_MAX) or float(target) != int(float(target)):
                    errors.append("%s: metric %s ordinal target %r debe ser entero en [0, %d]" % (iid, mid, target, levels.ORDINAL_SCALE_MAX))
            elif mtype == "numerica" and mid != "response_tokens":
                if not (0.0 <= float(target) <= 1.0):
                    errors.append("%s: metric %s numerica target %r fuera de [0, 1]" % (iid, mid, target))
            elif mtype == "binaria":
                if float(target) not in (0.0, 1.0):
                    errors.append("%s: metric %s binaria target %r debe ser 0 o 1" % (iid, mid, target))
        if not str(md.get("criterion", "")).strip():
            errors.append("%s: metric %s missing non-empty criterion text" % (iid, mid))
    la = mspec.get(levels.LEVEL_IDENTIFICATION_METRIC)
    if isinstance(la, dict):
        if la.get("type") != "binaria":
            errors.append("%s: level_identification_accuracy must have type binaria" % iid)
        if str(la.get("expected_level") or "") != exp_inferred:
            errors.append("%s: level_identification_accuracy.expected_level %r != %r" % (iid, la.get("expected_level"), exp_inferred))


def _validate_single_item(it: Dict[str, Any], errors: List[str], warnings: List[str]) -> None:
    iid = str(it.get("id") or "?")
    level = it.get("level")
    if level not in ("L5", "L4"):
        errors.append("%s: level inválido %r" % (iid, level))
        return
    group_expected = levels.SKILL_GROUP_BY_LEVEL[level]
    if it.get("group") != group_expected:
        errors.append("%s: group %r != %r" % (iid, it.get("group"), group_expected))
    if it.get("name") != Path(it["path"]).stem:
        errors.append("%s: frontmatter name %r debe coincidir con el nombre de fichero %r (como en skills)" % (iid, it.get("name"), Path(it["path"]).stem))

    um = it["user_message"]
    if not um.strip():
        errors.append("%s: empty user_message" % iid)
    if len(um.split()) < 80:
        warnings.append("%s: user_message corto (%d palabras)" % (iid, len(um.split())))
    if not it["l4_context"].strip():
        errors.append("%s: empty l4_context" % iid)
    for pat in FORBIDDEN_IN_USER_MESSAGE_PATTERNS:
        if util.search_any(um, [pat]):
            errors.append("%s: user_message revela el nivel o contiene etiqueta prohibida (%r)" % (iid, pat))

    if it["category"] not in levels.CATEGORIES_BY_LEVEL[level]:
        errors.append("%s: unknown category %r for level %s" % (iid, it["category"], level))
    if it["persona"] not in levels.PERSONAS:
        errors.append("%s: unknown persona %r" % (iid, it["persona"]))

    cat_to_skill = levels.CATEGORY_SKILL_BY_LEVEL[level].get(it["category"])
    if it.get("primary_skill") != cat_to_skill:
        errors.append("%s: primary_skill %r incoherente con category %r (esperado %r)" % (iid, it.get("primary_skill"), it["category"], cat_to_skill))
    if it.get("primary_skill") not in levels.SKILLS_BY_LEVEL[level]:
        errors.append("%s: primary_skill %r no pertenece a las skills de %s" % (iid, it.get("primary_skill"), level))

    reqs = it["requirements"]
    if [r.get("id") for r in reqs] != ["R1", "R2", "R3", "R4", "R5"]:
        errors.append("%s: requirements IDs must be R1..R5" % iid)
    for r in reqs:
        rid = r.get("id")
        grp = r.get("groups") or []
        if not str(r.get("text", "")).strip():
            errors.append("%s: requisito %s sin texto descriptivo" % (iid, rid))
        if not isinstance(grp, list) or not grp:
            errors.append("%s: requisito %s con groups vacío" % (iid, rid))
            continue
        sample = str(r.get("sample", ""))
        if not sample or not util.groups_match(sample, grp):
            errors.append("%s: sample de %s no cumple sus propios groups" % (iid, rid))
        for gi, or_grp in enumerate(grp):
            if not util.search_any(um, or_grp):
                errors.append("%s: requisito %s grupo OR %d %r NO aparece en user_message (debe ser foco real de la pregunta)" % (iid, rid, gi, or_grp))

    hinv = it["handoff_invariants"]
    if [h.get("id") for h in hinv] != ["INV1", "INV2", "INV3", "INV4"]:
        errors.append("%s: handoff_invariants IDs must be INV1..INV4" % iid)
    for h in hinv:
        grp = h.get("groups") or []
        if not util.groups_match(it["l4_context"], grp):
            errors.append("%s: handoff invariant %s groups do not match l4_context" % (iid, h.get("id")))
        if not all(util.search_any(um, or_grp) for or_grp in grp):
            errors.append("%s: handoff invariant %s tiene grupos que no aparecen en user_message" % (iid, h.get("id")))

    spec = it["spec"]
    if "oracle" in spec:
        errors.append("%s: spec no debe contener oracle (las métricas son genéricas parametrizadas)" % iid)
    try:
        for label, pat in collect_spec_regexes(spec):
            try:
                util.compile_folded(pat)
            except Exception as exc:
                errors.append("%s: bad regex at %s (%r): %s" % (iid, label, pat, exc))
    except Exception as exc:
        errors.append("%s: malformed groups structure: %s" % (iid, exc))

    judge = it.get("judge", {})
    if not str(judge.get("reference", "")).strip() or len(str(judge.get("reference", "")).split()) < 80:
        errors.append("%s: judge.reference debe existir y tener al menos 80 palabras (referencia orientativa para el juez)" % iid)

    exp_inferred = levels.EXPECTED_INFERRED_LEVEL_BY_LEVEL[level]
    if str(it.get("expected_inferred_level") or "") != exp_inferred:
        errors.append("%s: expected_inferred_level %r != %r" % (iid, it.get("expected_inferred_level"), exp_inferred))

    _validate_metric_defs(iid, level, exp_inferred, it.get("metrics_spec"), errors)

    prompt = build_full_prompt(level, it)
    if um not in prompt:
        errors.append("%s: full prompt missing user_message" % iid)
    if it["l4_context"] and it["l4_context"] in prompt:
        errors.append("%s: l4_context must NOT be injected into prompt (level must be inferred from user query)" % iid)
    if build_context_prefix("L5", it) != build_context_prefix("L4", it):
        errors.append("%s: context prefix must be identical for L5 and L4 (neutral autodetection)" % iid)


def validate_items(
    items: Sequence[Dict[str, Any]],
    check_distribution: bool = True,
    level: Optional[str] = None,
) -> Tuple[List[str], List[str]]:
    errors: List[str] = []
    warnings: List[str] = []

    by_level: Dict[str, List[Dict[str, Any]]] = {}
    for it in items:
        lvl = str(it.get("level") or "")
        by_level.setdefault(lvl, []).append(it)

    target_levels: List[str]
    if level in ("L5", "L4"):
        target_levels = [level]
        if set(by_level.keys()) - {level}:
            errors.append("Se pidió level=%s pero hay ítems de otros niveles: %r" % (level, sorted(by_level.keys())))
            return errors, warnings
        by_level.setdefault(level, [])
    elif level in (None, "both", "all"):
        target_levels = sorted(by_level.keys())
    else:
        errors.append("level inválido en validate_items: %r" % level)
        return errors, warnings

    for lvl in target_levels:
        sub = by_level.get(lvl, [])
        if lvl not in ("L5", "L4"):
            errors.append("Nivel inválido en lista: %r" % lvl)
            continue
        if check_distribution:
            if len(sub) != levels.ITEMS_PER_LEVEL:
                errors.append("Expected exactly %d items for %s, got %d" % (levels.ITEMS_PER_LEVEL, lvl, len(sub)))
            cat_counts: Dict[str, int] = {}
            per_counts: Dict[str, int] = {}
            for it in sub:
                cat_counts[it["category"]] = cat_counts.get(it["category"], 0) + 1
                per_counts[it["persona"]] = per_counts.get(it["persona"], 0) + 1
            if cat_counts != levels.EXPECTED_CATEGORY_COUNTS_BY_LEVEL[lvl]:
                errors.append("Category distribution %r != %r for %s" % (cat_counts, levels.EXPECTED_CATEGORY_COUNTS_BY_LEVEL[lvl], lvl))
            if per_counts != levels.EXPECTED_PERSONA_COUNTS:
                errors.append("Persona distribution %r != %r for %s" % (per_counts, levels.EXPECTED_PERSONA_COUNTS, lvl))

        ids = [it["id"] for it in sub]
        if len(set(ids)) != len(ids):
            errors.append("Duplicate item IDs in %s: %r" % (lvl, ids))
        expected_ids = sorted(["%s_%02d" % (lvl, i) for i in range(1, levels.ITEMS_PER_LEVEL + 1)]) if check_distribution else ids
        if check_distribution and sorted(ids) != expected_ids:
            errors.append("IDs de %s deben ser %r, recibidos %r" % (lvl, expected_ids, sorted(ids)))

        lvl_d = level_dir(lvl, USER_INTERACTION_DIR)
        if check_distribution:
            if not lvl_d.is_dir():
                errors.append("Falta directorio de interacciones %s" % lvl_d)
            else:
                md_files = sorted(p.name for p in lvl_d.glob("*.md"))
                loaded_files = sorted(Path(it["path"]).name for it in sub if Path(it["path"]).parent.resolve() == lvl_d.resolve())
                if md_files != loaded_files:
                    errors.append("%s contiene ficheros .md distintos de los cargados: disco=%r cargados=%r" % (lvl_d, md_files, loaded_files))
                if len(md_files) != levels.ITEMS_PER_LEVEL:
                    errors.append("%s debe contener exactamente %d markdowns, contiene %d" % (lvl_d, levels.ITEMS_PER_LEVEL, len(md_files)))
            stray_root_md = sorted(p.name for p in USER_INTERACTION_DIR.glob("*.md"))
            if stray_root_md:
                errors.append("No debe haber ficheros .md sueltos directamente en user_interaction/: %r" % stray_root_md)
            for legacy in ("L5", "L4"):
                leg = USER_INTERACTION_DIR / legacy
                if leg.exists():
                    errors.append("No debe existir carpeta antigua %s (usar user_interaction/<grupo>)" % leg)

        for it in sub:
            _validate_single_item(it, errors, warnings)

    return errors, warnings
