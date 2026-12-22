from __future__ import annotations

import json
import os
import re
import sys
import threading
import urllib.error
import urllib.request
from dataclasses import dataclass
from pathlib import Path

from app.core import config, look_store
from app.services import key_index

ANTHROPIC_VERSION = "2023-06-01"
MAX_TOKENS = 2048
PLAIN_ID = re.compile(r"^[A-Za-z0-9-]{1,48}$")
OPENCODE_LEGACY = "https://opencode.ai/zen/v1"
OPENCODE_MODELS = "https://opencode.ai/inference/v1/models"
OPENCODE_MESSAGES = "https://opencode.ai/inference/anthropic/v1/messages"
SECRETS_FILE = "provider-keys.sealed"
SECRETS_KEY_FILE = "provider-keys.key"
KEY_FOLDER = "FormCite"
KEYCHAIN_SERVICE = "FormCite model providers"
SEAL_TAG = b"fck1"
TURNS_KEPT = 8


@dataclass(frozen=True)
class Preset:
    id: str
    name: str
    base_url: str
    local: bool


PRESETS = (
    Preset("opencode-zen", "OpenCode", "https://opencode.ai/inference/openai/v1", False),
    Preset("opencode-go", "OpenCode Go", "https://opencode.ai/zen/go/v1", False),
    Preset("anthropic", "Anthropic", "https://api.anthropic.com/v1", False),
    Preset("openai", "OpenAI", "https://api.openai.com/v1", False),
    Preset("xai", "xAI", "https://api.x.ai/v1", False),
    Preset("google", "Google", "https://generativelanguage.googleapis.com/v1beta/openai", False),
    Preset("openrouter", "OpenRouter", "https://openrouter.ai/api/v1", False),
    Preset("ollama", "Ollama", "http://127.0.0.1:11434/v1", True),
    Preset("lmstudio", "LM Studio", "http://127.0.0.1:1234/v1", True),
)


class ProviderError(RuntimeError):
    pass


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


def _opener() -> urllib.request.OpenerDirector:
    from app.net import tls

    return urllib.request.build_opener(_NoRedirect, urllib.request.HTTPSHandler(context=tls.context()))


def preset(pid: str) -> Preset | None:
    return next((p for p in PRESETS if p.id == pid), None)


def key_ref(pid: str) -> str:
    return f"provider:{pid}"


def _entry(p: Preset) -> dict:
    return {"id": p.id, "kind": "preset", "name": p.name, "base_url": p.base_url, "model": "", "key_ref": key_ref(p.id)}


def _allowed(base: str, local: bool) -> bool:
    return base.startswith("https://") or (local and base.startswith("http://"))


def _loopback(base: str) -> bool:
    return bool(re.match(r"^http://(127\.0\.0\.1|localhost|\[::1\])(:|/|$)", base))


def _local(p: dict) -> bool:
    known = preset(str(p.get("id")))
    return p.get("kind") == "custom" or bool(known and known.local)


preset_local = _local


def normalised(raw: object) -> dict:
    data = raw if isinstance(raw, dict) else {}
    seen: list[str] = []
    out: list[dict] = []
    for p in data.get("list") or []:
        if not isinstance(p, dict):
            continue
        pid = str(p.get("id") or "")
        known = preset(pid)
        if not PLAIN_ID.match(pid) or pid in seen or (p.get("kind") != "custom" and not known):
            continue
        seen.append(pid)
        row = {"id": pid, "kind": "custom", "name": str(p.get("name") or "").strip()[:80], "base_url": str(p.get("base_url") or "").strip().rstrip("/"),
               "model": str(p.get("model") or "").strip()[:200], "key_ref": key_ref(pid)}
        if known:
            row["kind"], row["name"] = "preset", known.name
            legacy = pid == "opencode-zen" and row["base_url"] == OPENCODE_LEGACY
            if (not known.local and not legacy) or not row["base_url"]:
                row["base_url"] = known.base_url
        out.append(row)
    out.extend(_entry(p) for p in PRESETS if p.id not in seen)
    active = str(data.get("active") or "")
    return {"active": active if any(p["id"] == active for p in out) else PRESETS[0].id, "list": out}


def check(data: dict) -> None:
    for p in data["list"]:
        if p["base_url"] and not _allowed(p["base_url"], _local(p)):
            raise ProviderError(f"{p['name']}'s address must start with https:// (or http:// for a provider on your own network)")
        if p["kind"] == "custom" and not p["name"]:
            raise ProviderError("A provider of your own needs a name.")


def find(data: dict, pid: str | None = None) -> dict | None:
    want = pid or data.get("active")
    return next((p for p in data["list"] if p["id"] == want), None)


def stored() -> dict:
    return normalised(look_store.kept("providers"))


def save(data: dict) -> dict:
    clean = normalised(data)
    check(clean)
    look_store.keep("providers", clean)
    return clean


def assistant_enabled() -> bool:
    return look_store.kept("assistant").get("enabled") is True


def set_assistant(on: bool) -> bool:
    look_store.keep("assistant", {"enabled": bool(on)})
    return bool(on)


_sealing: dict[str, bytes] = {}
_seal_lock = threading.Lock()


def use_secrets_key(key: bytes) -> None:
    if len(key) != 32:
        raise ProviderError("the secrets key must be 32 bytes")
    _sealing["key"] = key


def _private_write(path: Path, data: bytes) -> None:
    part = path.with_name(path.name + f".part-{os.getpid()}")
    with os.fdopen(os.open(part, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600), "wb") as f:
        f.write(data)
    os.chmod(part, 0o600)
    os.replace(part, path)


def key_folder() -> Path:
    if sys.platform == "win32":
        base = Path(os.environ.get("APPDATA") or Path.home() / "AppData" / "Roaming")
    elif sys.platform == "darwin":
        base = Path.home() / "Library" / "Application Support"
    else:
        base = Path(os.environ.get("XDG_CONFIG_HOME") or Path.home() / ".config")
    folder = base / KEY_FOLDER
    if folder.resolve() == config.data_dir().resolve():
        raise ProviderError(f"the key folder {folder} is FormCite's data folder; set FORMCITE_DATA_DIR elsewhere")
    folder.mkdir(mode=0o700, parents=True, exist_ok=True)
    return folder


def _sealing_key(make: bool) -> bytes | None:
    if "key" in _sealing:
        return _sealing["key"]
    if config.on_android():
        raise ProviderError("the app gave the engine no key to open the provider keys with")
    held = key_folder() / SECRETS_KEY_FILE
    if not held.is_file():
        if not make:
            return None
        _private_write(held, os.urandom(32))
    key = held.read_bytes()
    if len(key) != 32:
        raise ProviderError(f"{held} is not a key FormCite wrote, so the provider keys cannot be opened")
    _sealing["key"] = key
    return key


def _sealed() -> dict[str, str]:
    from cryptography.exceptions import InvalidTag
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM

    path = config.data_dir() / SECRETS_FILE
    try:
        blob = path.read_bytes()
    except FileNotFoundError:
        return {}
    except OSError as exc:
        raise ProviderError(f"the provider keys in {path} cannot be read: {exc}") from None
    key = _sealing_key(make=False)
    if key is None or not blob.startswith(SEAL_TAG) or len(blob) < len(SEAL_TAG) + 12 + 16:
        raise ProviderError(f"the provider keys in {path} cannot be opened: their key is missing or the file is not FormCite's")
    try:
        data = json.loads(AESGCM(key).decrypt(blob[4:16], blob[16:], SEAL_TAG))
    except (InvalidTag, ValueError):
        raise ProviderError(f"the provider keys in {path} cannot be opened with this computer's key; nothing was changed") from None
    return {k: v for k, v in data.items() if isinstance(k, str) and isinstance(v, str)} if isinstance(data, dict) else {}


def _seal(keys: dict[str, str]) -> None:
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM

    nonce = os.urandom(12)
    key = _sealing_key(make=True)
    _private_write(config.data_dir() / SECRETS_FILE, SEAL_TAG + nonce + AESGCM(key).encrypt(nonce, json.dumps(keys).encode(), SEAL_TAG))


def _keyring():
    if config.on_android():
        return None
    try:
        import keyring
        from keyring.backends import fail

        ring = keyring.get_keyring()
        if isinstance(ring, fail.Keyring) or getattr(ring, "priority", 1) <= 0:
            return None
        ring.get_password(KEYCHAIN_SERVICE, "probe")
        return ring
    except Exception:
        return None


def key_set(pid: str, key: str) -> str:
    if not PLAIN_ID.match(pid):
        raise ProviderError(f"{pid!r} is not a provider id")
    key = key.strip()
    if not key or any(c.isspace() for c in key) or len(key) > 4096:
        raise ProviderError("That does not look like a key.")
    ring = _keyring()
    with _seal_lock:
        if ring is not None:
            try:
                ring.set_password(KEYCHAIN_SERVICE, key_ref(pid), key)
                saved = ring.get_password(KEYCHAIN_SERVICE, key_ref(pid)) == key
            except Exception:
                saved = False
            if saved:
                older = _sealed()
                if older.pop(pid, None) is not None:
                    _seal(older)
                key_index.note(pid, key, "keychain")
                return "keychain"
            try:
                ring.delete_password(KEYCHAIN_SERVICE, key_ref(pid))
            except Exception:
                pass
        _seal({**_sealed(), pid: key})
        key_index.note(pid, key, "file")
        return "file"


def key_clear(pid: str) -> None:
    ring = _keyring()
    with _seal_lock:
        if ring is not None:
            try:
                ring.delete_password(KEYCHAIN_SERVICE, key_ref(pid))
            except Exception:
                pass
        held = _sealed()
        if held.pop(pid, None) is not None:
            _seal(held)
        key_index.drop(pid)


def _kept(pid: str) -> tuple[str | None, str | None]:
    ring = _keyring()
    if ring is not None:
        try:
            key = ring.get_password(KEYCHAIN_SERVICE, key_ref(pid))
        except Exception as exc:
            raise ProviderError(f"the system keychain could not be read: {exc}") from None
        if key:
            return key, "keychain"
    key = _sealed().get(pid)
    return key, "file" if key else None


def _key(pid: str) -> str | None:
    held = key_index.held(pid)
    if held:
        return held
    key, kept = _kept(pid)
    if key and kept:
        key_index.note(pid, key, kept)
    else:
        key_index.drop(pid)
    return key


def _adopt(data: dict) -> None:
    if key_index.exists():
        return
    found = {}
    for p in data["list"]:
        try:
            key, kept = _kept(p["id"])
        except ProviderError:
            key, kept = " ", "keychain"
        if key and kept:
            found[p["id"]] = key_index.entry(key, kept)
    key_index.begin(found)


def key_views(data: dict) -> list[dict]:
    _adopt(data)
    out = []
    for p in data["list"]:
        said = key_index.summary(p["id"])
        out.append({"id": p["id"], "present": said is not None, "last4": (said or {}).get("last4") or None, "kept": (said or {}).get("kept")})
    return out


def ready(p: dict) -> bool:
    if not p.get("base_url") or not p.get("model"):
        return False
    if _local(p):
        return True
    _adopt(stored())
    return key_index.summary(p["id"]) is not None


def _request(p: dict, method: str, path: str, body: dict | None = None, timeout: float = 120) -> dict:
    base = p.get("base_url") or ""
    if not base or not _allowed(base, _local(p)):
        raise ProviderError(f"{p['name']} has no usable address; set it in Preferences, Providers")
    key = _key(p["id"])
    if key and not base.startswith("https://") and not _loopback(base):
        raise ProviderError(f"FormCite sends {p['name']}'s key only over https or to this device; change the address to https://")
    headers = {"Content-Type": "application/json", "Accept": "application/json", "User-Agent": f"{config.APP_TITLE}/{config.VERSION}"}
    if p["id"] == "anthropic" or path.endswith("/messages"):
        headers["anthropic-version"] = ANTHROPIC_VERSION
    if key:
        if p["id"] == "anthropic":
            headers["x-api-key"] = key
        else:
            headers["Authorization"] = f"Bearer {key}"
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(path if path.startswith("https://") else base + path, data=data, method=method, headers=headers)
    try:
        with _opener().open(req, timeout=timeout) as r:
            text = r.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as exc:
        raw = exc.read().decode("utf-8", "replace")
        try:
            parsed = json.loads(raw)
            err = parsed.get("error") if isinstance(parsed, dict) else None
            message = err.get("message") if isinstance(err, dict) else err
        except ValueError:
            message = None
        raise ProviderError(f"{p['name']} answered {exc.code}: {message or raw[:240]}") from None
    except (urllib.error.URLError, OSError) as exc:
        raise ProviderError(f"{p['name']} could not be reached: {exc}") from None
    try:
        return json.loads(text)
    except ValueError as exc:
        raise ProviderError(f"{p['name']} answered with something that is not JSON ({exc})") from None


def _opencode(p: dict, current: str, path: str) -> str:
    return current if p["id"] == "opencode-zen" and p.get("base_url") != OPENCODE_LEGACY else path


_models: dict[str, list[dict]] = {}


def _says_anthropic(entry: dict) -> bool:
    api = entry.get("api")
    if entry.get("recommended_api") == "messages" or (isinstance(api, dict) and "messages" in api):
        return True
    return any("anthropic" in str(entry.get(k) or "").lower() for k in ("owned_by", "provider", "type", "format"))


def models(p: dict) -> list[dict]:
    body = _request(p, "GET", _opencode(p, OPENCODE_MODELS, "/models"), timeout=20)
    rows = body.get("data") or body.get("models") or []
    out = {}
    for m in rows if isinstance(rows, list) else []:
        if not isinstance(m, dict):
            continue
        mid = str(m.get("id") or m.get("name") or "").removeprefix("models/")
        if mid:
            out[mid] = {"id": mid, "messages": p["id"] == "anthropic" or _says_anthropic(m)}
    listed = sorted(out.values(), key=lambda m: m["id"])
    _models[p["base_url"]] = listed
    return listed


def wire(p: dict, model: str) -> str:
    if p["id"] == "anthropic":
        return "messages"
    if p["id"] != "opencode-zen":
        return "chat-completions"
    if model.startswith("gpt-"):
        return "responses"
    listed = _models.get(p["base_url"])
    if listed is None:
        try:
            listed = models(p)
        except ProviderError:
            listed = []
    return "messages" if any(m["id"] == model and m["messages"] for m in listed) else "chat-completions"


def answers(p: dict) -> bool:
    try:
        _request(p, "GET", "/models", timeout=2)
        return True
    except ProviderError:
        return False


def _args(raw: object) -> dict:
    if isinstance(raw, dict):
        return raw
    try:
        value = json.loads(str(raw or "{}"))
    except ValueError:
        return {}
    return value if isinstance(value, dict) else {}


class Conversation:
    def __init__(self, p: dict, system: str, question: str, tools: list[dict]) -> None:
        if not p.get("model"):
            raise ProviderError(f"Choose a model for {p['name']} in Preferences, Providers.")
        self.p = p
        self.system = system
        self.wire = wire(p, p["model"])
        if self.wire == "chat-completions":
            self.tools = [{"type": "function", "function": {"name": t["name"], "description": t["description"], "parameters": t["schema"]}} for t in tools]
            self.items: list[dict] = [{"role": "system", "content": system}]
        elif self.wire == "responses":
            self.tools = [{"type": "function", "name": t["name"], "description": t["description"], "parameters": t["schema"]} for t in tools]
            self.items = []
        else:
            self.tools = [{"name": t["name"], "description": t["description"], "input_schema": t["schema"]} for t in tools]
            self.items = []
        self.items.append({"role": "user", "content": question})

    def step(self) -> tuple[str, list[dict]]:
        p = self.p
        if self.wire == "chat-completions":
            reply = _request(p, "POST", "/chat/completions", {"model": p["model"], "messages": self.items, **({"tools": self.tools} if self.tools else {})})
            message = ((reply.get("choices") or [{}])[0]).get("message")
            if not isinstance(message, dict):
                raise ProviderError(f"{p['name']} gave no answer")
            self.items.append(message)
            calls = [{"id": c.get("id"), "name": (c.get("function") or {}).get("name"), "args": _args((c.get("function") or {}).get("arguments"))} for c in message.get("tool_calls") or []]
            return str(message.get("content") or ""), [c for c in calls if c["id"] and c["name"]]
        if self.wire == "responses":
            reply = _request(p, "POST", "/responses", {"model": p["model"], "instructions": self.system, "input": self.items, **({"tools": self.tools} if self.tools else {})})
            output = [o for o in reply.get("output") or [] if isinstance(o, dict)]
            self.items.extend(output)
            calls = [{"id": o.get("call_id"), "name": o.get("name"), "args": _args(o.get("arguments"))} for o in output if o.get("type") == "function_call"]
            text = "\n".join(c.get("text", "") for o in output if o.get("type") == "message" for c in o.get("content") or [] if isinstance(c, dict))
            return text, [c for c in calls if c["id"] and c["name"]]
        body = {"model": p["model"], "max_tokens": MAX_TOKENS, "system": self.system, "messages": self.items, **({"tools": self.tools} if self.tools else {})}
        reply = _request(p, "POST", _opencode(p, OPENCODE_MESSAGES, "/messages"), body)
        content = [c for c in reply.get("content") or [] if isinstance(c, dict)]
        self.items.append({"role": "assistant", "content": content})
        calls = [{"id": c.get("id"), "name": c.get("name"), "args": c.get("input") or {}} for c in content if c.get("type") == "tool_use"]
        text = "\n".join(c.get("text", "") for c in content if c.get("type") == "text")
        return text, [c for c in calls if c["id"] and c["name"]]

    def answer(self, results: list[tuple[dict, str]]) -> None:
        if self.wire == "chat-completions":
            self.items.extend({"role": "tool", "tool_call_id": c["id"], "content": text} for c, text in results)
        elif self.wire == "responses":
            self.items.extend({"type": "function_call_output", "call_id": c["id"], "output": text} for c, text in results)
        else:
            self.items.append({"role": "user", "content": [{"type": "tool_result", "tool_use_id": c["id"], "content": text} for c, text in results]})
