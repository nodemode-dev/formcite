import os
import shutil
import stat
import sys
import tempfile
from dataclasses import dataclass
from pathlib import Path

from app.core import config
from app.store.errors import Invalid

FOLDER = "Agent"
COPY_PREFIX = "formcite-agent-"
F_GETPATH = 50
MAXPATHLEN = 1024
CHANGED = "{} changed after it was checked; try again"


@dataclass(frozen=True)
class Planned:
    given: str
    real: Path
    outside: bool
    dev: int
    ino: int


def granted() -> Path:
    folder = config.data_dir() / FOLDER
    folder.mkdir(mode=0o700, exist_ok=True)
    return Path(os.path.realpath(folder))


def _shaped(raw) -> str:
    if not isinstance(raw, str) or not raw:
        raise Invalid("path must be an absolute path")
    if raw != raw.strip() or any(ch in raw for ch in "\r\n\x00"):
        raise Invalid("path has spaces at its ends or a line break; give the absolute path exactly")
    if not os.path.isabs(raw):
        raise Invalid("path must be an absolute path")
    return raw


def plan(raw) -> Planned:
    given = _shaped(raw)
    real = Path(os.path.realpath(given))
    try:
        info = os.stat(real)
    except OSError as exc:
        raise Invalid(f"no file at {given}") from exc
    if not stat.S_ISREG(info.st_mode):
        raise Invalid(f"{given} is not a file")
    inside = real.is_relative_to(granted()) and info.st_nlink == 1 and not os.path.islink(given)
    return Planned(given=given, real=real, outside=not inside, dev=info.st_dev, ino=info.st_ino)


def fd_path(fd: int) -> Path | None:
    if sys.platform == "darwin":
        import fcntl
        try:
            raw = fcntl.fcntl(fd, F_GETPATH, b"\0" * MAXPATHLEN)
        except OSError:
            return None
        return Path(os.fsdecode(raw.split(b"\0", 1)[0]))
    if sys.platform.startswith("linux"):
        try:
            return Path(os.readlink(f"/proc/self/fd/{fd}"))
        except OSError:
            return None
    return None


def _checked(planned: Planned, fd: int) -> None:
    info = os.fstat(fd)
    if not stat.S_ISREG(info.st_mode) or (info.st_dev, info.st_ino) != (planned.dev, planned.ino):
        raise Invalid(CHANGED.format(planned.given))
    if planned.outside:
        return
    held = fd_path(fd)
    if info.st_nlink != 1 or held is None or not Path(os.path.realpath(held)).is_relative_to(granted()):
        raise Invalid(CHANGED.format(planned.given))


def snapshot(planned: Planned) -> tuple[Path, Path]:
    flags = os.O_RDONLY | (getattr(os, "O_NOFOLLOW_ANY", 0) or getattr(os, "O_NOFOLLOW", 0)) | getattr(os, "O_CLOEXEC", 0)
    folder = Path(tempfile.mkdtemp(prefix=COPY_PREFIX))
    try:
        try:
            fd = os.open(planned.real, flags)
        except OSError as exc:
            raise Invalid(f"could not open {planned.given}: it changed or is a link") from exc
        with os.fdopen(fd, "rb") as source:
            _checked(planned, source.fileno())
            target = folder / planned.real.name
            with open(target, "xb") as out:
                shutil.copyfileobj(source, out)
        return folder, target
    except BaseException:
        shutil.rmtree(folder, ignore_errors=True)
        raise


def drop(folder: Path | None) -> None:
    if folder is not None and folder.name.startswith(COPY_PREFIX):
        shutil.rmtree(folder, ignore_errors=True)
