import hashlib
import mimetypes
import os
import shutil
import tempfile
import unicodedata
from pathlib import Path
from typing import Any, Mapping

from app.store.libraries import Library

HASH_CHUNK = 1 << 20
MODES = ("copy", "move", "link")
STAGING = ".staging"
MAX_NAME_BYTES = 200
PDF_MAGIC = b"%PDF-"
UNSAFE = set('/\\:*?"<>|')


class FileStoreError(Exception):
    pass


class MissingFile(FileStoreError):
    pass


class NotAFile(FileStoreError):
    pass


class PathEscape(FileStoreError):
    pass


class BadMode(FileStoreError):
    pass


class HashMismatch(FileStoreError):
    pass


def sha256_of(path: str | os.PathLike[str]) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        while block := handle.read(HASH_CHUNK):
            digest.update(block)
    return digest.hexdigest()


def safe_name(name: str) -> str:
    clean = "".join(
        "_" if ch in UNSAFE or unicodedata.category(ch).startswith("C") else ch
        for ch in unicodedata.normalize("NFC", name)
    ).strip().lstrip(".")
    while len(clean.encode("utf-8")) > MAX_NAME_BYTES:
        stem, ext = os.path.splitext(clean)
        clean = (stem[:-1] + ext) if stem else clean[:-1]
    return clean or "file"


def _within(path: Path, folder: Path) -> bool:
    return path == folder or folder in path.parents


def _source(source: str | os.PathLike[str], library: Library) -> Path:
    raw = Path(source).expanduser()
    if not raw.exists():
        raise MissingFile(f"no file at {str(raw)!r}")
    path = raw.resolve()
    if path.is_dir():
        raise NotAFile(f"{str(path)!r} is a folder")
    if not path.is_file():
        raise NotAFile(f"{str(path)!r} is not a regular file")
    if _within(path, library.files_dir.resolve()):
        raise FileStoreError(f"{str(path)!r} is already inside the library's files folder")
    return path


def _hashed_copy(src: Path, dest_fd: int, dest: Path) -> str:
    digest = hashlib.sha256()
    with open(src, "rb") as reader, os.fdopen(dest_fd, "wb") as writer:
        while block := reader.read(HASH_CHUNK):
            digest.update(block)
            writer.write(block)
        writer.flush()
        os.fsync(writer.fileno())
    shutil.copystat(src, dest)
    return digest.hexdigest()


def _slot(library: Library, sha: str) -> Path:
    return library.files_dir / sha[:2] / sha


def _stored_in(slot: Path) -> Path | None:
    if not slot.is_dir():
        return None
    for entry in sorted(slot.iterdir()):
        if entry.is_file() and not entry.name.startswith("."):
            return entry
    return None


def _place(staged: Path, slot: Path, name: str, sha: str) -> Path:
    slot.mkdir(parents=True, exist_ok=True)
    existing = _stored_in(slot)
    if existing is not None:
        if sha256_of(existing) != sha:
            raise HashMismatch(f"stored file {str(existing)!r} no longer matches its hash")
        staged.unlink(missing_ok=True)
        return existing
    dest = slot / name
    try:
        os.link(staged, dest)
    except FileExistsError:
        staged.unlink(missing_ok=True)
        if sha256_of(dest) != sha:
            raise HashMismatch(f"a different file already sits at {str(dest)!r}")
        return dest
    except OSError:
        if dest.exists():
            raise FileStoreError(f"refusing to overwrite {str(dest)!r}")
        os.rename(staged, dest)
        return dest
    staged.unlink(missing_ok=True)
    return dest


def _mime(name: str, src: Path) -> str:
    known = mimetypes.guess_type(name)[0]
    if known:
        return known
    with open(src, "rb") as handle:
        return "application/pdf" if handle.read(len(PDF_MAGIC)) == PDF_MAGIC else "application/octet-stream"


def _result(sha: str, name: str, mime: str, size: int, mode: str, rel: str | None, linked: str | None) -> dict[str, Any]:
    return {
        "sha256": sha,
        "name": name,
        "mime": mime,
        "size": size,
        "mode": mode,
        "rel_path": rel,
        "source_path": linked,
    }


def store(library: Library, source: str | os.PathLike[str], mode: str, name: str | None = None) -> dict[str, Any]:
    if mode not in MODES:
        raise BadMode(f"mode must be one of {', '.join(MODES)}")
    src = _source(source, library)
    label = safe_name(name or src.name)
    size = src.stat().st_size
    mime = _mime(label, src)
    if mode == "link":
        return _result(sha256_of(src), label, mime, size, mode, None, str(src))
    staging = library.files_dir / STAGING
    staging.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(prefix=".in-", dir=staging)
    staged = Path(tmp)
    try:
        sha = _hashed_copy(src, fd, staged)
        dest = _place(staged, _slot(library, sha), label, sha)
    except BaseException:
        staged.unlink(missing_ok=True)
        raise
    if mode == "move":
        src.unlink()
    rel = dest.relative_to(library.root).as_posix()
    return _result(sha, label, mime, size, mode, rel, None)


def _field(row: Mapping[str, Any], key: str) -> Any:
    try:
        return row[key]
    except (KeyError, IndexError):
        return None


def abs_path(library: Library, row: Mapping[str, Any]) -> Path:
    if _field(row, "mode") == "link":
        linked = _field(row, "source_path")
        if not linked or not Path(linked).is_absolute():
            raise PathEscape("a linked file needs an absolute source_path")
        return Path(linked)
    rel = _field(row, "rel_path")
    if not rel or Path(rel).is_absolute():
        raise PathEscape(f"stored path {rel!r} must be relative to the library")
    files_dir = library.files_dir.resolve()
    path = (library.root / rel).resolve()
    if path == files_dir or not _within(path, files_dir):
        raise PathEscape(f"stored path {rel!r} escapes the library's files folder")
    return path


def exists(library: Library, row: Mapping[str, Any]) -> bool:
    return abs_path(library, row).is_file()


def consolidate(library: Library, row: Mapping[str, Any], move: bool = False) -> dict[str, Any]:
    if _field(row, "mode") != "link":
        return {key: _field(row, key) for key in ("sha256", "name", "mime", "size", "mode", "rel_path", "source_path")}
    path = abs_path(library, row)
    if not path.exists():
        raise MissingFile(f"linked file {str(path)!r} is gone")
    expected = _field(row, "sha256")
    if expected and sha256_of(path) != expected:
        raise HashMismatch(f"linked file {str(path)!r} changed since it was attached")
    return store(library, path, "move" if move else "copy", _field(row, "name"))


def remove(library: Library, row: Mapping[str, Any]) -> bool:
    if _field(row, "mode") == "link":
        return False
    path = abs_path(library, row)
    if not path.is_file():
        return False
    path.unlink()
    for folder in (path.parent, path.parent.parent):
        try:
            folder.rmdir()
        except OSError:
            break
    return True
