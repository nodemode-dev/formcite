import os
import shutil
import stat
import tempfile
from dataclasses import dataclass
from pathlib import Path

from app.core import config
from app.store.errors import Invalid

FOLDER = "Agent"
COPY_PREFIX = "formcite-agent-"


@dataclass(frozen=True)
class Planned:
    given: str
    real: Path
    outside: bool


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
    return Planned(given=given, real=real, outside=not inside)


def snapshot(planned: Planned) -> tuple[Path, Path]:
    flags = os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_CLOEXEC", 0)
    try:
        fd = os.open(planned.real, flags)
    except OSError as exc:
        raise Invalid(f"could not open {planned.given}: it changed or is a link") from exc
    folder = Path(tempfile.mkdtemp(prefix=COPY_PREFIX))
    try:
        with os.fdopen(fd, "rb") as source:
            info = os.fstat(source.fileno())
            if not stat.S_ISREG(info.st_mode) or (not planned.outside and info.st_nlink != 1):
                raise Invalid(f"{planned.given} changed after it was checked; try again")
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
