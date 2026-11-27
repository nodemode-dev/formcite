from dataclasses import dataclass, field

from app.store.errors import Invalid

MONTHS = ("jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec")
NAME_CHARS = set("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_-:./+'!$&*?^`|~[]<>")


@dataclass
class Entry:
    type: str
    key: str
    line: int
    fields: dict[str, str] = field(default_factory=dict)


class _Reader:
    def __init__(self, text: str):
        self.text = text
        self.pos = 0
        self.macros = {m: m for m in MONTHS}

    def line(self, pos: int | None = None) -> int:
        return self.text.count("\n", 0, self.pos if pos is None else pos) + 1

    def fail(self, message: str, pos: int | None = None):
        raise Invalid(f"BibTeX line {self.line(pos)}: {message}")

    def skip_space(self) -> None:
        while self.pos < len(self.text) and self.text[self.pos].isspace():
            self.pos += 1

    def peek(self) -> str:
        self.skip_space()
        return self.text[self.pos] if self.pos < len(self.text) else ""

    def expect(self, ch: str) -> None:
        if self.peek() != ch:
            found = self.text[self.pos] if self.pos < len(self.text) else "end of file"
            self.fail(f"expected '{ch}', found '{found}'")
        self.pos += 1

    def name(self, what: str) -> str:
        self.skip_space()
        start = self.pos
        while self.pos < len(self.text) and self.text[self.pos] in NAME_CHARS:
            self.pos += 1
        if start == self.pos:
            self.fail(f"expected {what}")
        return self.text[start:self.pos]

    def braced(self) -> str:
        start = self.pos
        depth = 0
        while self.pos < len(self.text):
            ch = self.text[self.pos]
            self.pos += 1
            if ch == "{":
                depth += 1
            elif ch == "}":
                depth -= 1
                if depth == 0:
                    return self.text[start + 1:self.pos - 1]
        self.fail("unbalanced braces in value", start)

    def quoted(self) -> str:
        start = self.pos
        self.pos += 1
        depth = 0
        while self.pos < len(self.text):
            ch = self.text[self.pos]
            self.pos += 1
            if ch == "{":
                depth += 1
            elif ch == "}":
                depth -= 1
                if depth < 0:
                    self.fail("unbalanced braces in quoted value", start)
            elif ch == '"' and depth == 0:
                return self.text[start + 1:self.pos - 1]
        self.fail("unterminated quoted value", start)

    def part(self) -> str:
        ch = self.peek()
        if ch == "{":
            return self.braced()
        if ch == '"':
            return self.quoted()
        if ch.isdigit():
            start = self.pos
            while self.pos < len(self.text) and self.text[self.pos].isdigit():
                self.pos += 1
            return self.text[start:self.pos]
        start = self.pos
        macro = self.name("a value").lower()
        if macro not in self.macros:
            self.fail(f"undefined string macro '{macro}'", start)
        return self.macros[macro]

    def value(self) -> str:
        pieces = [self.part()]
        while self.peek() == "#":
            self.pos += 1
            pieces.append(self.part())
        return "".join(pieces)

    def closer(self) -> str:
        ch = self.peek()
        if ch == "{":
            self.pos += 1
            return "}"
        if ch == "(":
            self.pos += 1
            return ")"
        self.fail("expected '{' or '(' after the entry type")

    def skip_block(self) -> None:
        ch = self.peek()
        if ch == "{":
            self.braced()
        elif ch == "(":
            start = self.pos
            depth = 0
            while self.pos < len(self.text):
                c = self.text[self.pos]
                self.pos += 1
                if c in "({":
                    depth += 1
                elif c in ")}":
                    depth -= 1
                    if depth == 0:
                        return
            self.fail("unbalanced parentheses", start)

    def string_def(self) -> None:
        close = self.closer()
        macro = self.name("a string name").lower()
        self.expect("=")
        self.macros[macro] = self.value()
        self.expect(close)

    def preamble(self) -> None:
        close = self.closer()
        self.value()
        self.expect(close)

    def entry(self, kind: str, at: int) -> Entry:
        close = self.closer()
        self.skip_space()
        start = self.pos
        while self.pos < len(self.text) and self.text[self.pos] not in ",}) \t\r\n":
            self.pos += 1
        key = self.text[start:self.pos]
        if not key:
            self.fail("missing citation key")
        out = Entry(kind, key, self.line(at))
        while True:
            ch = self.peek()
            if ch == close:
                self.pos += 1
                return out
            self.expect(",")
            if self.peek() == close:
                continue
            fname = self.name("a field name").lower()
            self.expect("=")
            if fname in out.fields:
                self.fail(f"field '{fname}' given twice in entry '{key}'")
            out.fields[fname] = self.value()

    def entries(self) -> list[Entry]:
        found = []
        while True:
            at = self.text.find("@", self.pos)
            if at < 0:
                return found
            self.pos = at + 1
            kind = self.name("an entry type after '@'").lower()
            if kind == "comment":
                self.skip_block()
            elif kind == "string":
                self.string_def()
            elif kind == "preamble":
                self.preamble()
            else:
                found.append(self.entry(kind, at))


def read(text: str) -> list[Entry]:
    return _Reader(text).entries()
