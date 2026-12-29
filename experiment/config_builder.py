from __future__ import annotations

import json
import os
import shutil
import subprocess
import tempfile
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from experiment import levels
from experiment import util

KNOWN_OPENCODE_EXE = Path(r"C:\Program Files\nodejs\node_modules\opencode-ai\bin\opencode.exe")
SANDBOX_ROOT = Path(tempfile.gettempdir()) / "als_experiment_sandboxes"

FORBIDDEN_ANCESTOR_NAMES = ("AGENTS.md", "CLAUDE.md", "opencode.json", "opencode.jsonc", ".git", ".opencode", ".claude")


def find_opencode_exe() -> Optional[str]:
    candidates: List[Path] = []
    env_bin = os.environ.get("OPENCODE_BIN")
    if env_bin:
        candidates.append(Path(env_bin))
    candidates.append(KNOWN_OPENCODE_EXE)
    which_exe = shutil.which("opencode.exe")
    if which_exe:
        candidates.append(Path(which_exe))
    for c in candidates:
        if c.is_file() and c.suffix.lower() == ".exe":
            return str(c)
    return None


def build_opencode_config(
    level: str,
    model: str,
    temperature: float = 0.2,
    max_steps: int = 6,
    condition: str = "skills",
) -> Dict[str, Any]:
    perm_skill: Dict[str, str] = {"*": "deny"}
    if condition == "skills":
        for lvl in ("L5", "L4"):
            for sid in levels.SKILLS_BY_LEVEL[lvl]:
                perm_skill[sid] = "allow"
    return {
        "model": model,
        "agent": {
            "build": {
                "temperature": temperature,
                "steps": max_steps,
            }
        },
        "permission": {
            "skill": perm_skill,
            "bash": "deny",
            "edit": "deny",
            "write": "deny",
            "external_directory": "deny",
            "webfetch": "deny",
            "websearch": "deny",
        },
    }


def build_env(
    level: str,
    model: str,
    temperature: float = 0.2,
    max_steps: int = 6,
    condition: str = "skills",
) -> Dict[str, str]:
    env = util.redact_api_keys_from_env(dict(os.environ))
    env.pop("OPENCODE_CONFIG", None)
    cfg = build_opencode_config(level, model, temperature, max_steps, condition)
    env["OPENCODE_CONFIG_CONTENT"] = json.dumps(cfg, ensure_ascii=False)
    env["OPENCODE_DISABLE_EXTERNAL_SKILLS"] = "1"
    env["OPENCODE_DISABLE_CLAUDE_CODE_SKILLS"] = "1"
    env["NO_COLOR"] = "1"
    return env


def check_ancestor_configs(sandbox: Path) -> List[str]:
    found: List[str] = []
    p = Path(sandbox).resolve().parent
    seen = set()
    while p not in seen:
        seen.add(p)
        for name in FORBIDDEN_ANCESTOR_NAMES:
            candidate = p / name
            if candidate.exists():
                found.append(str(candidate))
        if p.parent == p:
            break
        p = p.parent
    return found


def prepare_sandbox(
    base_dir: Path,
    level: str,
    condition: str,
    snap_skills: Dict[str, Dict[str, Any]],
) -> Tuple[Path, List[str]]:
    base_dir = Path(base_dir).resolve()
    sb_root = SANDBOX_ROOT.resolve()
    if sb_root not in base_dir.parents and base_dir != sb_root:
        raise ValueError("Sandbox %s must live under %s" % (base_dir, sb_root))
    warnings: List[str] = []
    if base_dir.exists():
        shutil.rmtree(str(base_dir))
    base_dir.mkdir(parents=True, exist_ok=True)

    if condition == "skills":
        for sid, sk in snap_skills.items():
            group = sk.get("group") or levels.SKILL_GROUP_BY_LEVEL.get(sk.get("level", ""), "")
            dest = base_dir / ".opencode" / "skills" / group / sid / "SKILL.md"
            util.write_text_atomic(dest, sk["raw_text"])

    ancestor_hits = check_ancestor_configs(base_dir)
    if ancestor_hits:
        warnings.append("Ancestor config/instruction files detected: %s" % ", ".join(ancestor_hits))
    return base_dir, warnings


def build_opencode_command(
    exe: str,
    sandbox: Path,
    model: str,
    prompt: str,
    task_id: str,
) -> List[str]:
    return [
        exe,
        "run",
        "--pure",
        "--print-logs",
        "--log-level",
        "INFO",
        "--dir",
        str(sandbox),
        "--agent",
        "build",
        "-m",
        model,
        "--format",
        "json",
        "--title",
        task_id,
        prompt,
    ]


def get_opencode_version(exe: Optional[str] = None, timeout_s: float = 15.0) -> Optional[str]:
    exe = exe or find_opencode_exe()
    if not exe:
        return None
    flags = getattr(subprocess, "CREATE_NO_WINDOW", 0) if os.name == "nt" else 0
    try:
        out = subprocess.run(
            [exe, "--version"],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            timeout=timeout_s,
            creationflags=flags,
        )
        txt = out.stdout.decode("utf-8", "replace").strip()
        return txt or None
    except Exception:
        return None
