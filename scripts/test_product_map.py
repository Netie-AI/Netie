"""DR-0006: every place that lists the product groups agrees, and no personal tool is sold."""
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PAGES = ("NETIE.md", "README.md", "docs/company/SERVICE-CATALOGUE.md",
         "White Paper - Why/WP-001-accountable-ai-operating-system.md")
GROUPS = ("Sold to companies", "Personal edition", "Founder's own tools", "Underneath")
PERSONAL = ("butler", "tracker", "planner", "owner console", "home page")


def rows(text: str) -> dict[str, str]:
    found = {}
    for line in text.splitlines():
        for group in GROUPS:
            if line.startswith(f"| {group} |"):
                found[group] = line
    return found


def problems(texts: dict[str, str]) -> list[str]:
    out, first = [], None
    for page, text in texts.items():
        got = rows(text)
        out += [f"{page}: no row for {g}" for g in GROUPS if g not in got]
        sold = got.get("Sold to companies", "").lower()
        out += [f"{page}: {p} is in the sold group" for p in PERSONAL if p in sold]
        first = first or got
        if got != first:
            out.append(f"{page}: group table differs from {next(iter(texts))}")
    return out


class ProductMap(unittest.TestCase):
    def setUp(self) -> None:
        self.texts = {p: (ROOT / p).read_text(encoding="utf-8") for p in PAGES}

    def test_pages_agree(self) -> None:
        self.assertEqual(problems(self.texts), [])

    def test_check_can_fail(self) -> None:
        missing = dict(self.texts, **{"README.md": ""})
        self.assertTrue(problems(missing))
        sold = {k: v.replace("DMS / Spaces, Crew, Deck", "DMS / Spaces, Tracker, Deck") for k, v in self.texts.items()}
        self.assertTrue(any("tracker is in the sold group" in p for p in problems(sold)))


if __name__ == "__main__":
    unittest.main()
