import json
import os
import sys
from pathlib import Path

from app import __version__

APP_NAME = "formcite"
APP_TITLE = "FormCite"
VERSION = __version__
FRONTEND_PORT = 5330
PREVIEW_PORT = 5331
BACKEND_PORT = 8330
BACKEND_DIR = Path(__file__).resolve().parents[2]
REPO_DIR = BACKEND_DIR.parent


def _load_env_file() -> None:
    env_file = BACKEND_DIR / ".env"
    if not env_file.is_file():
        return
    for line in env_file.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        if value.strip():
            os.environ.setdefault(key.strip(), value.strip())


_load_env_file()


def env(key: str, default: str | None = None) -> str | None:
    value = os.environ.get(f"FORMCITE_{key}")
    return default if value is None else value


def _ensure(path: Path) -> Path:
    path.mkdir(parents=True, exist_ok=True)
    return path


def data_dir() -> Path:
    raw = env("DATA_DIR")
    folder = _ensure(Path(raw).expanduser() if raw else Path.home() / "FormCite")
    key = str(folder.resolve())
    if key not in _SETTLED:
        _SETTLED.add(key)
        from app.core.data_folder import settle
        settle(folder.resolve())
    return folder


_SETTLED: set[str] = set()


def discovery_path() -> Path:
    return data_dir() / "engine.json"


def resource_dir() -> Path:
    return Path(getattr(sys, "_MEIPASS", BACKEND_DIR))


def is_desktop() -> bool:
    return env("DESKTOP") == "1"


def on_android() -> bool:
    return env("PLATFORM") == "android"


def port() -> int:
    return int(env("ENGINE_PORT") or BACKEND_PORT)


def cors_origins() -> list[str]:
    raw = env("CORS_ORIGINS")
    if raw:
        return [o.strip() for o in raw.split(",") if o.strip()]
    ui = int(env("UI_PORT") or FRONTEND_PORT)
    return [
        f"http://localhost:{ui}",
        f"http://127.0.0.1:{ui}",
        f"http://localhost:{PREVIEW_PORT}",
        f"http://127.0.0.1:{PREVIEW_PORT}",
        "tauri://localhost",
        "http://tauri.localhost",
    ]


def dist_dir() -> Path | None:
    raw = env("DIST")
    if raw and (Path(raw) / "index.html").is_file():
        return Path(raw)
    return None


def write_json(path: Path, info: dict) -> None:
    path.write_text(json.dumps(info), encoding="utf-8")
