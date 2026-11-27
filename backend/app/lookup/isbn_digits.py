def check13(first12: str) -> str:
    total = sum(int(d) * (3 if i % 2 else 1) for i, d in enumerate(first12))
    return str((10 - total % 10) % 10)


def check10(first9: str) -> str:
    total = sum(int(d) * w for d, w in zip(first9, range(10, 1, -1)))
    value = (11 - total % 11) % 11
    return "X" if value == 10 else str(value)


def to13(isbn10: str) -> str:
    body = "978" + isbn10[:9]
    return body + check13(body)


def to10(isbn13: str) -> str | None:
    if not isbn13.startswith("978"):
        return None
    return isbn13[3:12] + check10(isbn13[3:12])
