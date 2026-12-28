import re
import unicodedata

ACCENTS = {
    "'": "\u0301", "`": "\u0300", "^": "\u0302", '"': "\u0308", "~": "\u0303", "=": "\u0304", ".": "\u0307",
    "u": "\u0306", "v": "\u030c", "H": "\u030b", "c": "\u0327", "k": "\u0328", "r": "\u030a", "d": "\u0323",
    "b": "\u0331",
}
SPECIALS = {
    "ss": "\u00df", "o": "\u00f8", "O": "\u00d8", "ae": "\u00e6", "AE": "\u00c6", "oe": "\u0153", "OE": "\u0152",
    "aa": "\u00e5", "AA": "\u00c5", "l": "\u0142", "L": "\u0141", "i": "\u0131", "j": "\u0237",
    "dh": "\u00f0", "DH": "\u00d0", "th": "\u00fe", "TH": "\u00de", "ng": "\u014b", "NG": "\u014a",
}
ESCAPES = {"&": "&", "%": "%", "$": "$", "#": "#", "_": "_", "{": "\ue000", "}": "\ue001"}
STYLE_COMMANDS = ("emph", "textit", "textbf", "textsc", "texttt", "textrm", "textsf", "textup", "textnormal", "mathrm")
DOTLESS = {"\u0131": "i", "\u0237": "j"}

_SPECIAL = re.compile(r"\\(" + "|".join(sorted(SPECIALS, key=len, reverse=True)) + r")(?![A-Za-z])(?:\{\}|\s*)")
_SYMBOL_ACCENT = re.compile(r"\\(['`^\"~=.])\s*(?:\{\s*([^{}\\])\s*\}|([A-Za-z\u0131\u0237]))")
_LETTER_ACCENT = re.compile(r"\\([uvHckrdb])(?:\s*\{\s*([^{}\\])\s*\}|\s+([A-Za-z\u0131\u0237]))")
_ESCAPE = re.compile(r"\\([&%$#_{}])")
_STYLE = re.compile(r"\\(?:" + "|".join(STYLE_COMMANDS) + r")\s*(?=\{)")
_ASCII_MARK = re.compile(r"\\(?:textascii(tilde|circum)(?![A-Za-z])(?:\{\}|\s*)|([~^])\{\})")
_UNESCAPE = {"\\": "\\textbackslash{}", "&": "\\&", "%": "\\%", "$": "\\$", "#": "\\#", "_": "\\_", "{": "\\{", "}": "\\}",
             "~": "\\textasciitilde{}", "^": "\\textasciicircum{}"}


def read_marks(value: str, tilde: str = "~") -> str:
    return _ASCII_MARK.sub(lambda m: tilde if (m.group(1) or m.group(2)) in ("tilde", "~") else "^", value)


def _accent(match: re.Match) -> str:
    base = match.group(2) or match.group(3)
    base = DOTLESS.get(base, base)
    return unicodedata.normalize("NFC", base + ACCENTS[match.group(1)])


def to_unicode(value: str) -> str:
    text = _ESCAPE.sub(lambda m: ESCAPES[m.group(1)], read_marks(value, "\ue002"))
    text = _STYLE.sub("", text)
    text = _SPECIAL.sub(lambda m: SPECIALS[m.group(1)], text)
    text = _SYMBOL_ACCENT.sub(_accent, text)
    text = _LETTER_ACCENT.sub(_accent, text)
    text = text.replace("---", "\u2014").replace("--", "\u2013")
    text = text.replace("``", "\u201c").replace("''", "\u201d")
    text = text.replace("~", " ")
    text = text.replace("{", "").replace("}", "")
    text = text.replace("\ue000", "{").replace("\ue001", "}").replace("\ue002", "~")
    return re.sub(r"\s+", " ", text).strip()


def to_latex(value: str) -> str:
    return "".join(_UNESCAPE.get(ch, ch) for ch in value)
