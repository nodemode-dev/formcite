import re
import time
import unicodedata
from pathlib import Path
from statistics import median

from app.lookup import pdf

MAX_PAGES = 2000
MAX_PARAGRAPHS = 50000
MAX_CHARS = 4000
GAP = 1.35
SHORT = 0.7
ENDS = tuple(".!?:;\u3002\uff01\uff1f\u2026")
CLOSERS = "\"')]}\u2019\u201d\u00bb"
LIGATURES = re.compile("[\ufb00-\ufb06]")
RAW_LIGATURES = str.maketrans({"\x1b": "ff", "\x1c": "fi", "\x1d": "fl", "\x1e": "ffi", "\x1f": "ffl"})


def _clean(text: str) -> str:
    text = LIGATURES.sub(lambda m: unicodedata.normalize("NFKC", m.group()), text.translate(RAW_LIGATURES))
    text = "".join(" " if unicodedata.category(c) in ("Cc", "Cs", "Cn") else c for c in unicodedata.normalize("NFC", text))
    return " ".join(text.split())


def _place(tm: list, cm: list) -> tuple[float, float, float]:
    x = tm[4] * cm[0] + tm[5] * cm[2] + cm[4]
    y = tm[4] * cm[1] + tm[5] * cm[3] + cm[5]
    up = abs(tm[2] * cm[1] + tm[3] * cm[3]) or 1.0
    return x, y, up


def _lines(page) -> list[dict]:
    done: list[dict] = []
    line: dict = {}

    def close() -> None:
        nonlocal line
        text = _clean(line.get("text", ""))
        if text:
            done.append({**line, "text": text})
        elif line.get("text") is not None and done:
            done[-1]["blank"] = True
        line = {}

    def visit(text, cm, tm, font, size) -> None:
        if not text:
            return
        x, y, up = _place(tm, cm)
        for n, part in enumerate(text.split("\n")):
            if n:
                close()
            if part.strip() and not line.get("text", "").strip():
                line.update(x=x, y=y, size=(size or 0) * up)
            if part or n:
                line["text"] = line.get("text", "") + part

    page.extract_text(visitor_text=visit)
    close()
    return done


def _ended(text: str) -> bool:
    return text.rstrip(CLOSERS).endswith(ENDS)


def _breaks(prev: dict, cur: dict, lead: float, widest: int) -> bool:
    if prev.get("blank"):
        return True
    size = max(prev["size"], cur["size"]) or 10.0
    if abs(prev["size"] - cur["size"]) > 0.15 * size:
        return True
    down = prev["y"] - cur["y"]
    ended = _ended(prev["text"])
    if down < -0.5 * size:
        return ended
    if lead and down > GAP * lead:
        return True
    if ended and cur["x"] > prev["x"] + 0.7 * size:
        return True
    return ended and len(prev["text"]) < SHORT * widest


def _wide(ch: str) -> bool:
    return "\u2e80" <= ch <= "\ua4cf" or "\uf900" <= ch <= "\ufaff" or "\uff00" <= ch <= "\uffef"


def _join(left: str, right: str) -> str:
    if left.endswith("\u00ad"):
        return left[:-1] + right
    if len(left) > 1 and left[-1] in "-\u2010" and left[-2].isalpha() and right[0].islower():
        return left[:-1] + right
    if _wide(left[-1]) and _wide(right[0]):
        return left + right
    return f"{left} {right}"


def _pieces(text: str) -> list[str]:
    out = []
    while len(text) > MAX_CHARS:
        cut = text.rfind(" ", MAX_CHARS // 2, MAX_CHARS)
        cut = cut if cut > 0 else MAX_CHARS
        out.append(text[:cut].strip())
        text = text[cut:].strip()
    return out + [text] if text else out


def paragraphs(page) -> list[str]:
    lines = _lines(page)
    steps = [a["y"] - b["y"] for a, b in zip(lines, lines[1:])]
    steps = [s for s, b in zip(steps, lines[1:]) if 0 < s < 3 * (b["size"] or 10.0)]
    lead = median(steps) if steps else 0.0
    out: list[str] = []
    text, widest = "", 0
    for n, line in enumerate(lines):
        if n and _breaks(lines[n - 1], line, lead, widest):
            out += _pieces(text)
            text, widest = "", 0
        text = _join(text, line["text"]) if text else line["text"]
        widest = max(widest, len(line["text"]))
    return out + _pieces(text)


def read(path: str | Path, pause: float = 0.0) -> dict:
    reader = pdf._open(pdf._check_file(str(path)))
    count = len(reader.pages)
    found: list[tuple[int, str]] = []
    for index in range(min(count, MAX_PAGES)):
        try:
            texts = paragraphs(reader.pages[index])
        except Exception:
            texts = []
        found += [(index + 1, text) for text in texts]
        if len(found) >= MAX_PARAGRAPHS:
            break
        if pause:
            time.sleep(pause)
    cut = count > MAX_PAGES or len(found) >= MAX_PARAGRAPHS
    return {"pages": count, "paragraphs": found[:MAX_PARAGRAPHS], "truncated": cut}
