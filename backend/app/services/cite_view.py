from app.core import config
from app.services import formatting
from app.services import library as svc

API = 1
MAX_LIMIT = 100


def status(host: str, scope: str) -> dict:
    current = svc.library_current()
    engine = formatting.status()
    return {
        "api": API,
        "app": config.APP_TITLE,
        "version": config.VERSION,
        "library": {"name": current["name"], "counts": current["counts"]},
        "style_engine": {"available": engine["available"], "name": engine["engine"], "version": engine["version"]},
        "caller": {"host": host, "scope": scope},
    }
