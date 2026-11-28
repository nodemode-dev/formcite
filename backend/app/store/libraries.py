import json
import os
import re
import tempfile
import threading
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from app.core.config import data_dir

DEFAULT_NAME = "Library"
REGISTRY_NAME = "libraries.json"
NAME_PATTERN = re.compile(r"^[A-Za-z0-9][A-Za-z0-9 ._-]{0,63}$")

_lock = threading.RLock()


class LibraryError(Exception):
    pass


class InvalidName(LibraryError):
    pass


class UnknownLibrary(LibraryError):
    pass


class DuplicateLibrary(LibraryError):
    pass


@dataclass(frozen=True)
class Library:
    name: str
    root: Path
    db_path: Path = field(init=False)
    files_dir: Path = field(init=False)

    def __post_init__(self) -> None:
        root = Path(self.root).expanduser()
        root = (root if root.is_absolute() else data_dir() / root).resolve()
        object.__setattr__(self, "root", root)
        object.__setattr__(self, "db_path", root / "library.sqlite")
        object.__setattr__(self, "files_dir", root / "files")

    def as_dict(self) -> dict[str, str]:
        return {
            "name": self.name,
            "root": str(self.root),
            "db_path": str(self.db_path),
            "files_dir": str(self.files_dir),
        }


def registry_path() -> Path:
    return data_dir() / REGISTRY_NAME


def validate_name(name: Any) -> str:
    if not isinstance(name, str):
        raise InvalidName("library name must be text")
    clean = name.strip()
    if not NAME_PATTERN.match(clean) or clean.endswith("."):
        raise InvalidName(
            "library name must be 1 to 64 letters, digits, spaces, dots, dashes or underscores, "
            "start with a letter or digit and not end with a dot"
        )
    return clean


def _read() -> dict[str, Any]:
    try:
        data = json.loads(registry_path().read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    return data if isinstance(data, dict) else {}


def _write(data: dict[str, Any]) -> None:
    target = registry_path()
    fd, tmp = tempfile.mkstemp(prefix=".libraries.", suffix=".tmp", dir=target.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            json.dump(data, handle, indent=2)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(tmp, target)
    except BaseException:
        Path(tmp).unlink(missing_ok=True)
        raise


def _entries(data: dict[str, Any]) -> list[Library]:
    out: list[Library] = []
    seen: set[str] = set()
    for item in data.get("libraries") or []:
        if not isinstance(item, dict):
            continue
        try:
            name = validate_name(item.get("name"))
        except InvalidName:
            continue
        root = item.get("root")
        if not isinstance(root, str) or not root or name.casefold() in seen:
            continue
        seen.add(name.casefold())
        out.append(Library(name, Path(root)))
    return out


def _stored_root(root: Path) -> str:
    home = data_dir().resolve()
    return root.relative_to(home).as_posix() if root.is_relative_to(home) else str(root)


def _save(libs: list[Library], current_name: str | None) -> None:
    _write({
        "current": current_name,
        "libraries": [{"name": lib.name, "root": _stored_root(lib.root)} for lib in libs],
    })


def _prepare(lib: Library) -> Library:
    lib.files_dir.mkdir(parents=True, exist_ok=True)
    return lib


def _loaded() -> tuple[list[Library], str]:
    data = _read()
    libs = _entries(data)
    if not libs:
        libs = [_prepare(Library(DEFAULT_NAME, data_dir() / DEFAULT_NAME))]
        _save(libs, DEFAULT_NAME)
        return libs, DEFAULT_NAME
    names = {lib.name for lib in libs}
    chosen = data.get("current")
    if chosen not in names:
        chosen = libs[0].name
        _save(libs, chosen)
    return libs, chosen


def _find(libs: list[Library], name: str) -> Library:
    key = name.strip().casefold() if isinstance(name, str) else ""
    for lib in libs:
        if lib.name.casefold() == key:
            return lib
    raise UnknownLibrary(f"no library named {name!r}")


def listing() -> list[dict[str, Any]]:
    with _lock:
        libs, chosen = _loaded()
    return [
        {**lib.as_dict(), "current": lib.name == chosen, "exists": lib.root.is_dir()}
        for lib in libs
    ]


def current() -> Library:
    with _lock:
        libs, chosen = _loaded()
        return _prepare(_find(libs, chosen))


def get(name: str) -> Library:
    with _lock:
        libs, _ = _loaded()
        return _find(libs, name)


def create(name: str, root: str | os.PathLike[str] | None = None) -> Library:
    clean = validate_name(name)
    with _lock:
        libs, chosen = _loaded()
        if any(lib.name.casefold() == clean.casefold() for lib in libs):
            raise DuplicateLibrary(f"a library named {clean!r} already exists")
        lib = Library(clean, Path(root) if root is not None else data_dir() / clean)
        if lib.root.exists() and not lib.root.is_dir():
            raise LibraryError(f"library root {str(lib.root)!r} is not a folder")
        for other in libs:
            if other.root == lib.root:
                raise DuplicateLibrary(f"library {other.name!r} already uses {str(lib.root)!r}")
        _prepare(lib)
        _save(libs + [lib], chosen)
        return lib


def use(name: str) -> Library:
    with _lock:
        libs, _ = _loaded()
        lib = _prepare(_find(libs, name))
        _save(libs, lib.name)
        return lib


def forget(name: str) -> Library:
    with _lock:
        libs, chosen = _loaded()
        lib = _find(libs, name)
        rest = [other for other in libs if other.name != lib.name]
        if chosen == lib.name:
            chosen = rest[0].name if rest else None
        _save(rest, chosen)
        return lib
