import threading
import time

_LOCKS: dict[str, threading.Lock] = {}
_LAST: dict[str, float] = {}
_HOLD: dict[str, float] = {}
_GUARD = threading.Lock()


def _lock_for(name: str) -> threading.Lock:
    with _GUARD:
        return _LOCKS.setdefault(name, threading.Lock())


def wait_turn(name: str, interval: float) -> None:
    with _lock_for(name):
        last = _LAST.get(name)
        ready = max(last + interval if last is not None else 0.0, _HOLD.get(name, 0.0))
        gap = ready - time.monotonic()
        if gap > 0:
            time.sleep(gap)
        _LAST[name] = time.monotonic()


def hold(name: str, seconds: float) -> None:
    with _GUARD:
        _HOLD[name] = max(_HOLD.get(name, 0.0), time.monotonic() + max(0.0, seconds))
