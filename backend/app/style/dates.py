from __future__ import annotations

import html
import json
import re
from itertools import chain, takewhile
from typing import Any, Callable

DATE_FIELDS = ("accessed", "available-date", "event-date", "issued", "original-date", "submitted")
LIMITS = ((-32768, 32767), (1, 21), (1, 31))
RAW = re.compile(r"([0-9]{1,5})(?![0-9])(?:-([0-9]{1,3})(?![0-9])(?:-([0-9]{1,3})(?![0-9])|(?!-))|(?!-))(?!/)")
YEARS = range(10000, 32768)
LATE, EARLY = range(30000, 32768), range(10000, 30000)
DATE_RULE = re.compile(r"<date\b[^>]*\bvariable=[\"']([a-z-]+)[\"'][^>]*(?<!/)>(.*?)</date>", re.DOTALL)
TWO_DIGITS = re.compile(r"<date-part\b(?=[^>]*\bname=[\"']year[\"'])(?=[^>]*\bform=[\"']short[\"'])")


def _plain(raw: str) -> bool:
    found = RAW.match(raw)
    if not found:
        return False
    year, month, day = found.groups()
    return int(year) <= 32767 and 1 <= int(month or 1) <= 12 and 1 <= int(day or 1) <= 31


def _numbers(group: Any) -> list[int]:
    out: list[int] = []
    for part in group if isinstance(group, list) else []:
        if part == "":
            continue
        if len(out) == len(LIMITS):
            break
        try:
            number = int(part)
        except (TypeError, ValueError, OverflowError):
            break
        low, high = LIMITS[len(out)]
        if not low <= number <= high:
            break
        out.append(number)
    return out


def _groups(value: dict[str, Any]) -> list[Any]:
    parts = value.get("date-parts")
    return parts if isinstance(parts, list) else []


def _said(value: dict[str, Any]) -> str:
    loose = [str(p) for group in _groups(value) if isinstance(group, list) for p in group if p is not None]
    for text in (value.get("raw"), value.get("literal"), " ".join(loose)):
        line = " ".join(str(text or "").split())
        if line:
            return line
    return ""


def _fit_one(value: dict[str, Any]) -> tuple[dict[str, Any], str]:
    season, raw = value.get("season"), value.get("raw")
    kept: dict[str, Any] = {}
    if isinstance(season, (str, int)) and not isinstance(season, bool):
        kept["season"] = str(season)
    if isinstance(raw, (str, int)) and _plain(str(raw)):
        return {"raw": str(raw), **kept}, ""
    spans = [numbers for numbers in map(_numbers, _groups(value)) if numbers]
    if not spans:
        return {}, _said(value)
    first, last = spans[0], spans[-1]
    circa = {"circa": value.get("circa") in (True, "true")}
    if 0 < first[0] < last[0]:
        return circa, f"{first[0]}\u2013{last[0]}"
    if first[0] == last[0]:
        first = [a for a, _ in takewhile(lambda pair: pair[0] == pair[1], zip(first, last))]
    return {"date-parts": [first], **kept, **circa}, ""


def _order(text: str) -> tuple[int, str]:
    year = re.search(r"[0-9]{4}", text)
    return int(year.group()) if year else 10000, text


def fit(items: list[dict[str, Any]], style: str = "", asked: str = "") -> tuple[list[dict[str, Any]], dict[str, str]]:
    short = {name for name, body in DATE_RULE.findall(style) if TWO_DIGITS.search(body)}
    fitted = [dict(item) for item in items]
    waiting: list[tuple[dict[str, Any], str, dict[str, Any], str]] = []
    for item in fitted:
        for key in DATE_FIELDS:
            value = item.get(key)
            if isinstance(value, dict):
                date, text = _fit_one(value)
                if text and key in short:
                    del item[key]
                elif text:
                    waiting.append((item, key, date, text))
                elif date:
                    item[key] = date
                else:
                    del item[key]
            elif key in item and (isinstance(value, bool) or not isinstance(value, (str, int))):
                del item[key]
    if not waiting:
        return fitted, {}
    runs = re.findall(r"[0-9]{5,}", f"{json.dumps(fitted)} {style} {asked}")
    taken = {run[at:at + 5] for run in runs for at in range(len(run) - 4)}
    numbers: dict[str, int] = {}
    for text in sorted({text for *_, text in waiting}, key=_order):
        year = _order(text)[0]
        for number in chain(range(year * 10, year * 10 + 10), LATE, EARLY):
            if number in YEARS and str(number) not in taken:
                taken.add(str(number))
                numbers[text] = number
                break
    for item, key, date, text in waiting:
        if text in numbers:
            item[key] = {"date-parts": [[numbers[text]]], **date}
        else:
            del item[key]
    return fitted, {str(number): text for text, number in numbers.items()}


def put_back(out: dict[str, Any], words: dict[str, str]) -> dict[str, Any]:
    if not words:
        return out
    find = re.compile("(" + "|".join(words) + ")(?:([a-z])(?![a-z]))?")

    def swap(line: str, escape: Callable[[str], str]) -> str:
        def one(found: re.Match) -> str:
            text, letter = words[found.group(1)], found.group(2) or ""
            return escape(text + ("-" if letter and text[-1].isalpha() else "") + letter)
        return find.sub(one, line)

    def entry(row: dict[str, Any]) -> dict[str, Any]:
        return {**row, "text": swap(row["text"], str), "html": swap(row["html"], lambda t: html.escape(t, quote=False))}

    return {**out, "citations": [entry(r) for r in out["citations"]], "bibliography": [entry(r) for r in out["bibliography"]]}
