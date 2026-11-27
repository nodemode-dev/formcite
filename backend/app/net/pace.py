import threading
import time

_LOCKS: dict[str, threading.Lock] = {}
_LAST: dict[str, float] = {}
_GUARD = threading.Lock()


def _lock_for(name: str) -> threading.Lock:
    with _GUARD:
        return _LOCKS.setdefault(name, threading.Lock())


def wait_turn(name: str, interval: float) -> None:
    with _lock_for(name):
        last = _LAST.get(name)
        if last is not None:
            gap = interval - (time.monotonic() - last)
            if gap > 0:
                time.sleep(gap)
        _LAST[name] = time.monotonic()
