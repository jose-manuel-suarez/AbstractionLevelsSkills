from __future__ import annotations

import hashlib
import json
import math
import os
import re
import unicodedata
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Sequence, Tuple

_REGEX_CACHE: Dict[str, "re.Pattern[str]"] = {}
_HEX_DIGITS = set("0123456789abcdefABCDEF")


def fold_text(text: Any) -> str:
    if text is None:
        return ""
    s = unicodedata.normalize("NFD", str(text))
    return "".join(ch.lower() for ch in s if unicodedata.category(ch) != "Mn")


def fold_pattern(pattern: str) -> str:
    out: List[str] = []
    i = 0
    n = len(pattern)
    while i < n:
        ch = pattern[i]
        if ch == "\\" and i + 1 < n:
            nxt = pattern[i + 1]
            if nxt == "u" and i + 5 < n and all(c in _HEX_DIGITS for c in pattern[i + 2:i + 6]):
                uni = chr(int(pattern[i + 2:i + 6], 16))
                out.append(re.escape(fold_text(uni)))
                i += 6
                continue
            if nxt == "x" and i + 3 < n and all(c in _HEX_DIGITS for c in pattern[i + 2:i + 4]):
                uni = chr(int(pattern[i + 2:i + 4], 16))
                out.append(re.escape(fold_text(uni)))
                i += 4
                continue
            out.append(pattern[i:i + 2])
            i += 2
            continue
        if ch.isalpha():
            out.append(fold_text(ch))
        else:
            out.append(ch)
        i += 1
    return "".join(out)


def compile_folded(pattern: str) -> "re.Pattern[str]":
    key = fold_pattern(pattern)
    pat = _REGEX_CACHE.get(key)
    if pat is None:
        pat = re.compile(key, re.IGNORECASE | re.DOTALL)
        _REGEX_CACHE[key] = pat
    return pat


def re_search_ft(ftext: str, pattern: str):
    return compile_folded(pattern).search(ftext)


def re_finditer_ft(ftext: str, pattern: str):
    return compile_folded(pattern).finditer(ftext)


def search_any(text: str, patterns: Sequence[str]) -> bool:
    ft = fold_text(text)
    for p in patterns:
        if re_search_ft(ft, p) is not None:
            return True
    return False


def groups_match_ft(ftext: str, groups: Sequence[Sequence[str]]) -> bool:
    for grp in groups:
        if not any(re_search_ft(ftext, p) is not None for p in grp):
            return False
    return True


def groups_match(text: str, groups: Sequence[Sequence[str]]) -> bool:
    return groups_match_ft(fold_text(text), groups)


_NEG_RE = re.compile(
    r"(?:\bno\b(?!\s*-)|\bsin\b|\bnunca\b|\bjamas\b|\bneutral\w*|"
    r"independiente\s+(?:de|del)\b|\bevita\w*|\bprohibid\w*|"
    r"fuera\s+de\s+(?:su\s+)?alcance|posterg\w+\s+(?:a|al)\s+l3|"
    r"corresponde\s+(?:a|al)\s+l3|\brechaz\w*|\bdescart\w*)"
)
_SENT_SPLIT_RE = re.compile(r"\.(?=\s)|[;!?\n]")


def is_negated_before_ft(ftext: str, start: int, window: int = 45) -> bool:
    seg = ftext[max(0, start - window):start]
    last_end = 0
    for m in _SENT_SPLIT_RE.finditer(seg):
        last_end = m.end()
    tail = seg[last_end:]
    return _NEG_RE.search(tail) is not None


def count_unnegated_ft(ftext: str, patterns: Sequence[str], window: int = 45) -> Tuple[int, List[str]]:
    count = 0
    previews: List[str] = []
    for p in patterns:
        for m in re_finditer_ft(ftext, p):
            if not is_negated_before_ft(ftext, m.start(), window=window):
                count += 1
                if len(previews) < 12:
                    s = m.start()
                    e = min(len(ftext), m.end() + 40)
                    previews.append(ftext[s:e].replace("\n", " ")[:120])
    return count, previews


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: Path) -> str:
    return sha256_bytes(Path(path).read_bytes())


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def read_text(path: Path) -> str:
    return Path(path).read_text(encoding="utf-8")


def write_text_atomic(path: Path, text: str) -> None:
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_name(p.name + ".tmp.%d" % os.getpid())
    tmp.write_text(text, encoding="utf-8")
    os.replace(str(tmp), str(p))


def write_json_atomic(path: Path, obj: Any) -> None:
    write_text_atomic(path, json.dumps(obj, ensure_ascii=False, indent=2, sort_keys=False) + "\n")


def read_json(path: Path) -> Any:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def mean(xs: Sequence[float]) -> float:
    return sum(xs) / len(xs) if xs else 0.0


def sample_sd(xs: Sequence[float]) -> float:
    n = len(xs)
    if n < 2:
        return 0.0
    m = mean(xs)
    return math.sqrt(sum((x - m) ** 2 for x in xs) / (n - 1))


def quantile(xs: Sequence[float], q: float) -> float:
    if not xs:
        return 0.0
    s = sorted(xs)
    if len(s) == 1:
        return float(s[0])
    pos = q * (len(s) - 1)
    lo = int(math.floor(pos))
    hi = min(lo + 1, len(s) - 1)
    frac = pos - lo
    return float(s[lo] * (1.0 - frac) + s[hi] * frac)


def median(xs: Sequence[float]) -> float:
    return quantile(xs, 0.5)


def clamp01(x: float) -> float:
    return max(0.0, min(1.0, float(x)))


def parse_frontmatter(text: str) -> Tuple[Dict[str, Any], str]:
    if not text.startswith("---"):
        raise ValueError("Missing YAML frontmatter start '---'")
    lines = text.splitlines()
    if lines[0].strip() != "---":
        raise ValueError("First line must be '---'")
    end_idx = None
    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            end_idx = i
            break
    if end_idx is None:
        raise ValueError("Unclosed frontmatter")
    meta: Dict[str, Any] = {}
    i = 1
    while i < end_idx:
        line = lines[i]
        if not line.strip():
            i += 1
            continue
        if line.startswith(" ") or line.startswith("\t"):
            i += 1
            continue
        if ":" not in line:
            raise ValueError("Malformed frontmatter line: %r" % line)
        key, val = line.split(":", 1)
        key = key.strip()
        val = val.strip()
        if val == ">":
            parts: List[str] = []
            j = i + 1
            while j < end_idx and (lines[j].startswith(" ") or not lines[j].strip()):
                if lines[j].strip():
                    parts.append(lines[j].strip())
                j += 1
            meta[key] = " ".join(parts)
            i = j
            continue
        if val == "" and key == "metadata":
            sub: Dict[str, Any] = {}
            j = i + 1
            while j < end_idx and lines[j].startswith(("  ", "\t")):
                sline = lines[j].strip()
                if sline and ":" in sline:
                    sk, sv = sline.split(":", 1)
                    sub[sk.strip()] = sv.strip().strip('"').strip("'")
                j += 1
            meta[key] = sub
            i = j
            continue
        meta[key] = val.strip('"').strip("'")
        i += 1
    body = "\n".join(lines[end_idx + 1:]).lstrip("\n")
    return meta, body


def extract_spec_json(text: str, marker: str = "<!-- EXPERIMENT_SPEC_JSON -->") -> Dict[str, Any]:
    if marker not in text:
        raise ValueError("Missing marker %s" % marker)
    tail = text.split(marker, 1)[1]
    m = re.search(r"```json\s*(.*?)```", tail, flags=re.DOTALL)
    if not m:
        raise ValueError("Missing ```json block after %s" % marker)
    return json.loads(m.group(1))


def extract_marked_block(text: str, start_marker: str, end_marker: str) -> str:
    if start_marker not in text or end_marker not in text:
        raise ValueError("Missing markers %s / %s" % (start_marker, end_marker))
    return text.split(start_marker, 1)[1].split(end_marker, 1)[0].strip()


def redact_api_keys_from_env(env: Dict[str, str]) -> Dict[str, str]:
    out = dict(env)
    for k in list(out.keys()):
        uk = k.upper()
        if uk in ("OPENAI_API_KEY", "DEEPSEEK_API_KEY", "ANTHROPIC_API_KEY") or ("API_KEY" in uk and uk != "GEMINI_API_KEY"):
            out.pop(k, None)
    return out
