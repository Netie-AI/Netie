"""Strip overclaims. A draft that cannot cite a catalog URL does not ship."""

from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path

_DATA = Path(__file__).resolve().parent / "data" / "claims_deny.json"
_HASHED = Path(__file__).resolve().parent / "data" / "claims_deny_hashed.json"
_WORD = re.compile(r"[a-z0-9]+")


def _hashed_names() -> frozenset[str]:
    payload = json.loads(_HASHED.read_text(encoding="utf-8"))
    return frozenset(str(h) for h in payload["sha256"])


def name_hash(word: str) -> str:
    return hashlib.sha256(word.strip().lower().encode("utf-8")).hexdigest()


def find_private_names(text: str) -> list[str]:
    """Words whose hash is on the private list. Reported by hash prefix, never by the word."""
    names = _hashed_names()
    hits = {h for h in (name_hash(w) for w in _WORD.findall(text.lower())) if h in names}
    return sorted(f"private-name:{h[:8]}" for h in hits)


def _phrases() -> list[str]:
    payload = json.loads(_DATA.read_text(encoding="utf-8"))
    return [p.lower() for p in payload["phrases"]]


def laptop_ascii(text: str) -> str:
    """NETIE.md rule 10: no em dash, curly quotes, arrow glyphs."""
    table = {
        "\u2014": "-",
        "\u2013": "-",
        "\u2018": "'",
        "\u2019": "'",
        "\u201c": '"',
        "\u201d": '"',
        "\u2192": "->",
        "\u2026": "...",
        "\xa0": " ",
    }
    out = text
    for src, dst in table.items():
        out = out.replace(src, dst)
    return out


def find_denied(text: str) -> list[str]:
    """Flag denied phrases unless they appear as an explicit negation."""
    lowered = text.lower()
    hits: list[str] = []
    for p in _phrases():
        start = 0
        while True:
            idx = lowered.find(p, start)
            if idx < 0:
                break
            window = lowered[max(0, idx - 12) : idx]
            if window.endswith("not an ") or window.endswith("not a ") or window.endswith("not "):
                start = idx + len(p)
                continue
            hits.append(p)
            break
    return hits + find_private_names(text)


def assert_clean(text: str) -> str:
    """Return laptop-ASCII text or raise ValueError listing denied phrases."""
    cleaned = laptop_ascii(text)
    hits = find_denied(cleaned)
    if hits:
        raise ValueError("denied claims: " + ", ".join(hits))
    return cleaned
