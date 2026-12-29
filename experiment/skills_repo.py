from __future__ import annotations

import re
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from experiment import PROJECT_ROOT
from experiment import levels
from experiment import util

SKILLS_DIR = PROJECT_ROOT / ".opencode" / "skills"

ENGLISH_PHRASES = [
    "Use when", "Used when", "This skill", "Respond in the language", "Level boundary",
    "Not allowed", "Do NOT", "Output structure", "Final self-check", "You must",
    "Answer in the", "Problem Formulation", "Hybrid Decomposer", "Feasibility Gate",
    "Algorithm Family Selector", "Encoding & Constraint", "Modular Pattern Composer",
    "Logical Resource Estimator", "allowed in L", "forbidden in L",
]

ENGLISH_FOLDER_WORDS = {
    "problem", "framer", "hybrid", "decomposer", "contract", "gen", "feasibility", "gate",
    "algo", "selector", "encoding", "designer", "pattern", "composer", "resource", "estimator",
    "framing", "solver", "checker", "builder",
}

_EN_STOPWORDS = re.compile(
    r"\b(the|and|with|without|when|which|from|this|that|into|only|must|should|always|never|for each)\b",
    re.IGNORECASE,
)


def skill_group_for_id(sid: str) -> str:
    for lvl, ids in levels.SKILLS_BY_LEVEL.items():
        if sid in ids:
            return levels.SKILL_GROUP_BY_LEVEL[lvl]
    raise KeyError("Unknown skill id %r" % sid)


def skill_level_for_id(sid: str) -> str:
    for lvl, ids in levels.SKILLS_BY_LEVEL.items():
        if sid in ids:
            return lvl
    raise KeyError("Unknown skill id %r" % sid)


def looks_spanish(text: str) -> Tuple[bool, List[str]]:
    issues: List[str] = []
    for phrase in ENGLISH_PHRASES:
        if phrase.lower() in text.lower():
            issues.append("English phrase: %s" % phrase)
    for i, line in enumerate(text.splitlines(), 1):
        clean = re.sub(r"`[^`]*`", "", line)
        if len(_EN_STOPWORDS.findall(clean)) >= 3:
            issues.append("English-heavy line %d" % i)
    return len(issues) == 0, issues


def is_spanish_folder_name(name: str) -> bool:
    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", name):
        return False
    if name.startswith(("l5-", "l4-", "l3-", "l2-", "l1-")):
        return False
    parts = name.split("-")
    return not any(part in ENGLISH_FOLDER_WORDS for part in parts)


def load_skill_file(path: Path, group: str = "") -> Dict[str, Any]:
    path = Path(path)
    raw = util.read_text(path)
    meta, body = util.parse_frontmatter(raw)
    md = meta.get("metadata") if isinstance(meta.get("metadata"), dict) else {}
    grp = group or str(md.get("group") or path.parent.parent.name)
    return {
        "id": path.parent.name,
        "group": grp,
        "name": str(meta.get("name", "")),
        "logical_id": str(md.get("logical_id", "")),
        "abstraction_level": str(md.get("abstraction_level", "")),
        "level": str(md.get("abstraction_level", "")),
        "license": str(meta.get("license", "")),
        "description": str(meta.get("description", "")),
        "body": body,
        "raw_text": raw,
        "sha256": util.sha256_text(raw),
        "path": str(path),
        "relative_dir": "%s/%s" % (grp, path.parent.name) if grp else path.parent.name,
        "frontmatter": meta,
    }


def validate_skill(skill: Dict[str, Any], expected_id: str, expected_group: str, expected_level: str) -> List[str]:
    errors: List[str] = []
    sid = skill["id"]
    if sid != expected_id:
        errors.append("%s: skill folder name %r != expected %r" % (expected_id, sid, expected_id))
    if skill["name"] != sid:
        errors.append("%s: frontmatter name %r != folder id" % (sid, skill["name"]))
    if skill["group"] != expected_group:
        errors.append("%s: group %r != %r" % (sid, skill["group"], expected_group))
    if not is_spanish_folder_name(sid):
        errors.append("%s: folder name must be Spanish kebab-case without l4-/l5- prefix" % sid)
    expected_logical = "skill.%s.%s" % (expected_level.lower(), sid)
    if skill["logical_id"] != expected_logical:
        errors.append("%s: logical_id %r != %r" % (sid, skill["logical_id"], expected_logical))
    if skill["abstraction_level"] != expected_level:
        errors.append("%s: abstraction_level %r != %r" % (sid, skill["abstraction_level"], expected_level))
    if skill["license"] != "MIT":
        errors.append("%s: license %r != MIT" % (sid, skill["license"]))
    desc = skill["description"].strip()
    if not desc or not util.fold_text(desc).startswith("usar"):
        errors.append("%s: description must start with 'Usar' in Spanish" % sid)
    if "Responde siempre en español" not in skill["body"]:
        errors.append("%s: missing instruction 'Responde siempre en español'" % sid)
    ok, issues = looks_spanish(skill["raw_text"])
    if not ok:
        for iss in issues[:5]:
            errors.append("%s: not Spanish: %s" % (sid, iss))
    return errors


def all_expected_skill_ids() -> List[str]:
    return sorted(levels.SKILLS_BY_LEVEL["L5"] + levels.SKILLS_BY_LEVEL["L4"])


def validate_all_skills(skills_dir: Path = SKILLS_DIR) -> Tuple[Dict[str, Dict[str, Any]], List[str], List[str]]:
    skills_dir = Path(skills_dir)
    skills: Dict[str, Dict[str, Any]] = {}
    errors: List[str] = []
    warnings: List[str] = []
    expected_group_names = {levels.SKILL_GROUP_BY_LEVEL["L5"], levels.SKILL_GROUP_BY_LEVEL["L4"]}

    if not skills_dir.is_dir():
        errors.append("Skills directory does not exist: %s" % skills_dir)
        return skills, errors, warnings

    top_dirs = sorted(p.name for p in skills_dir.iterdir() if p.is_dir())
    top_files = sorted(p.name for p in skills_dir.iterdir() if p.is_file())
    for tf in top_files:
        errors.append("Unexpected file directly inside .opencode/skills (must only contain the 2 group folders): %s" % tf)
    for extra_dir in sorted(set(top_dirs) - expected_group_names):
        errors.append("Unexpected top-level directory in .opencode/skills (expected only %s and %s): %s" % (
            levels.SKILL_GROUP_BY_LEVEL["L5"], levels.SKILL_GROUP_BY_LEVEL["L4"], extra_dir))
    for missing_group in sorted(expected_group_names - set(top_dirs)):
        errors.append("Missing skill group directory: %s" % missing_group)

    for lvl in ("L5", "L4"):
        group_name = levels.SKILL_GROUP_BY_LEVEL[lvl]
        group_dir = skills_dir / group_name
        if not group_dir.is_dir():
            continue
        child_dirs = sorted(p.name for p in group_dir.iterdir() if p.is_dir())
        expected_children = set(levels.SKILLS_BY_LEVEL[lvl])
        for missing_child in sorted(expected_children - set(child_dirs)):
            errors.append("Missing skill %s inside %s" % (missing_child, group_name))
        for extra_child in sorted(set(child_dirs) - expected_children):
            errors.append("Unexpected skill folder %s inside %s (check Spanish name / no l4-l5 prefix)" % (extra_child, group_name))
        for stray in sorted(p.name for p in group_dir.iterdir() if p.is_file()):
            errors.append("Unexpected file directly inside group %s: %s" % (group_name, stray))
        if len(child_dirs) != 4:
            errors.append("Group %s must contain exactly 4 skill folders, found %d" % (group_name, len(child_dirs)))

        for sid in levels.SKILLS_BY_LEVEL[lvl]:
            p = group_dir / sid / "SKILL.md"
            if not p.is_file():
                continue
            for extra_file in p.parent.iterdir():
                if extra_file.is_file() and extra_file.name != "SKILL.md":
                    errors.append("Unexpected extra file inside skill folder %s: %s" % (sid, extra_file.name))
            try:
                sk = load_skill_file(p, group=group_name)
            except Exception as exc:
                errors.append("Failed to load %s: %s" % (p, exc))
                continue
            errors.extend(validate_skill(sk, sid, group_name, lvl))
            skills[sid] = sk

    found_md = sorted(skills_dir.rglob("*.md"))
    expected_md_count = 8
    if len(found_md) != expected_md_count:
        extra = [str(p.relative_to(skills_dir)) for p in found_md if p.parent.name not in all_expected_skill_ids()]
        if extra:
            errors.append("Extra .md files inside .opencode/skills: %s" % ", ".join(extra))
        elif len(found_md) > expected_md_count:
            warnings.append("Found %d .md files under .opencode/skills" % len(found_md))

    return skills, errors, warnings


def skills_fingerprint(skills: Dict[str, Dict[str, Any]], level: Optional[str] = None) -> str:
    if level is not None:
        ids = sorted(sid for sid in skills.keys() if sid in levels.SKILLS_BY_LEVEL[level])
    else:
        ids = sorted(skills.keys(), key=lambda s: (skills[s].get("group", ""), s))
    payload = "\n".join("%s/%s:%s" % (skills[sid]["group"], sid, skills[sid]["sha256"]) for sid in ids)
    return util.sha256_text(payload)


def all_expected_skills_map(skills: Dict[str, Dict[str, Any]]) -> Dict[str, Dict[str, Any]]:
    out: Dict[str, Dict[str, Any]] = {}
    for lvl in ("L5", "L4"):
        for sid in levels.SKILLS_BY_LEVEL[lvl]:
            if sid in skills:
                out[sid] = skills[sid]
    return out


def snapshot_skills(run_dir: Path, level: str, skills: Dict[str, Dict[str, Any]]) -> Dict[str, Any]:
    run_dir = Path(run_dir)
    snap_dir = run_dir / "skills_snapshot"
    selected = all_expected_skills_map(skills)
    meta_skills: Dict[str, Any] = {}
    for sid, sk in selected.items():
        grp = sk.get("group") or skills_repo_group_of(sid)
        rel = "%s/%s/SKILL.md" % (grp, sid)
        dest = snap_dir / rel
        util.write_text_atomic(dest, sk["raw_text"])
        meta_skills[sid] = {
            "logical_id": sk["logical_id"],
            "group": grp,
            "sha256": sk["sha256"],
            "relative_path": rel,
            "bytes": len(sk["raw_text"].encode("utf-8")),
        }
    manifest = {
        "level": level,
        "target_group": levels.SKILL_GROUP_BY_LEVEL[level],
        "groups": [levels.SKILL_GROUP_BY_LEVEL["L5"], levels.SKILL_GROUP_BY_LEVEL["L4"]],
        "skills": meta_skills,
        "fingerprint": skills_fingerprint(selected, None),
    }
    util.write_json_atomic(snap_dir / "manifest.json", manifest)
    return manifest


def skills_repo_group_of(sid: str) -> str:
    return skill_group_for_id(sid)


def load_snapshot_skills(run_dir: Path, level: str) -> Dict[str, Dict[str, Any]]:
    run_dir = Path(run_dir)
    snap_dir = run_dir / "skills_snapshot"
    manifest_path = snap_dir / "manifest.json"
    expected_hashes: Dict[str, str] = {}
    expected_paths: Dict[str, str] = {}
    expected_groups: Dict[str, str] = {}
    if manifest_path.is_file():
        man = util.read_json(manifest_path)
        for sid, info in man.get("skills", {}).items():
            expected_hashes[sid] = info.get("sha256", "")
            expected_paths[sid] = info.get("relative_path", "")
            expected_groups[sid] = info.get("group", "")
    default_groups = {sid: skill_group_for_id(sid) for sid in all_expected_skill_ids()}
    sids_to_load = sorted(expected_hashes.keys()) if expected_hashes else sorted(default_groups.keys())
    out: Dict[str, Dict[str, Any]] = {}
    for sid in sids_to_load:
        group = expected_groups.get(sid) or default_groups.get(sid) or skill_group_for_id(sid)
        rel = expected_paths.get(sid) or ("%s/%s/SKILL.md" % (group, sid))
        p = snap_dir / rel
        if not p.is_file():
            raise FileNotFoundError("Missing snapshotted skill %s in %s" % (sid, snap_dir))
        sk = load_skill_file(p, group=group)
        if expected_hashes.get(sid) and expected_hashes[sid] != sk["sha256"]:
            raise ValueError("Snapshot hash mismatch for skill %s" % sid)
        out[sid] = sk
    return out
