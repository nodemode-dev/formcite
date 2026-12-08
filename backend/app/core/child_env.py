import os
import sys

LIBRARY_VARS = ("LD_LIBRARY_PATH",)


def for_system(base: dict | None = None) -> dict:
    env = dict(os.environ if base is None else base)
    for var in LIBRARY_VARS:
        original = env.pop(var + "_ORIG", None)
        if original is not None:
            env[var] = original
        elif getattr(sys, "frozen", False):
            env.pop(var, None)
    return env
