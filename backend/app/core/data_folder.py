import json
import os
import tempfile
from pathlib import Path

REGISTRY = "libraries.json"
DATABASE = "library.sqlite"


def _inside(path: Path, folder: Path) -> bool:
    try:
        path.relative_to(folder)
    except ValueError:
        return False
    return True


def _foreign_folder(root: Path, folder: Path) -> bool:
    parent = root.parent
    if not root.exists():
        return True
    return parent != folder and (parent / REGISTRY).is_file()


def place(raw: str, folder: Path) -> str:
    root = Path(raw).expanduser()
    if not root.is_absolute():
        return raw
    root = Path(os.path.normpath(root))
    if _inside(root, folder):
        return str(root)
    here = folder / root.name
    if (here / DATABASE).is_file() and _foreign_folder(root, folder):
        return str(here)
    return str(root)


def settle(folder: Path) -> bool:
    target = folder / REGISTRY
    try:
        data = json.loads(target.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return False
    if not isinstance(data, dict) or not isinstance(data.get("libraries"), list):
        return False
    changed = False
    for item in data["libraries"]:
        if not isinstance(item, dict) or not isinstance(item.get("root"), str) or not item["root"]:
            continue
        fixed = place(item["root"], folder)
        if fixed != item["root"]:
            item["root"] = fixed
            changed = True
    if not changed:
        return False
    fd, tmp = tempfile.mkstemp(prefix=".libraries.", suffix=".tmp", dir=folder)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            json.dump(data, handle, indent=2)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(tmp, target)
    except BaseException:
        Path(tmp).unlink(missing_ok=True)
        raise
    return True
