from __future__ import annotations

import argparse
import difflib
import json
import sys
from pathlib import Path

from app.style import get_engine

HERE = Path(__file__).resolve().parent
STYLES = [
    "apa",
    "modern-language-association",
    "chicago-author-date",
    "ieee",
    "harvard-cite-them-right",
    "nature",
    "american-medical-association",
    "nlm-citation-sequence",
    "chicago-notes",
]
LOCALE = "en-US"
LOCALE_CASES = [("apa", "de-DE"), ("chicago-author-date", "fr-FR")]


def _dump(data: object) -> str:
    return json.dumps(data, indent=2, ensure_ascii=False) + "\n"


def _cases(engine, items, citations):
    for style in STYLES:
        yield style, lambda s=style: engine.render(s, items, citations, LOCALE)
    for style, locale in LOCALE_CASES:
        yield f"{style}.{locale}", lambda s=style, loc=locale: engine.render(s, items, citations, loc)
    for path in sorted((HERE / "custom").glob("*.csl")):
        xml = path.read_text(encoding="utf-8")
        yield f"custom-{path.stem}", lambda x=xml: engine.render_with_style(x, items, citations, LOCALE)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="app.style.regression.run")
    parser.add_argument("--update", action="store_true")
    parser.add_argument("--diff", action="store_true")
    parser.add_argument("--expected", type=Path, default=HERE / "expected")
    args = parser.parse_args(argv)

    engine = get_engine()
    if not engine.available():
        print(f"FAIL engine: {engine.unavailable_reason()}")
        return 2

    items = json.loads((HERE / "references.json").read_text(encoding="utf-8"))
    citations = json.loads((HERE / "citations.json").read_text(encoding="utf-8"))
    expected_dir = args.expected
    expected_dir.mkdir(exist_ok=True)

    failed = 0
    for style, render in _cases(engine, items, citations):
        target = expected_dir / f"{style}.json"
        try:
            got = _dump(render())
        except Exception as exc:
            print(f"FAIL {style}: render raised {exc}")
            failed += 1
            continue
        if args.update:
            target.write_text(got, encoding="utf-8")
            print(f"UPDATED {style} ({engine.version()})")
            continue
        if not target.exists():
            print(f"FAIL {style}: no expected file, run with --update")
            failed += 1
            continue
        want = target.read_text(encoding="utf-8")
        if got == want:
            print(f"PASS {style} ({engine.version()})")
            continue
        changed = sum(1 for line in difflib.ndiff(want.splitlines(), got.splitlines()) if line[:1] in "+-")
        print(f"FAIL {style}: {changed} changed lines against expected/{style}.json")
        if args.diff:
            sys.stdout.writelines(difflib.unified_diff(want.splitlines(True), got.splitlines(True), f"expected/{style}.json", "rendered"))
        failed += 1
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
