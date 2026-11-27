import hmac
import secrets
import time
from typing import Any

from app.service import store
from app.store.errors import Invalid, NotFound


class WrongSecret(Exception):
    pass


def _expire(data: dict[str, Any], now: int) -> None:
    kept = []
    for req in data["requests"]:
        if req["status"] in ("pending", "approved") and now >= req["expires"]:
            req["status"] = "expired"
        if now - req["created"] < store.KEEP_SECONDS:
            kept.append(req)
    data["requests"] = kept


def public(req: dict[str, Any]) -> dict[str, Any]:
    return {
        "id": req["id"],
        "host": req["host"],
        "name": req["name"],
        "scope": req["scope"],
        "status": req["status"],
        "created_at": store.stamp(req["created"]),
        "expires_at": store.stamp(req["expires"]),
    }


def ask(host: Any, name: Any, scope: Any = "read") -> dict[str, Any]:
    host = store.label(host, "host")
    name = store.label(name or host, "name")
    scope = store.scope_of(scope)
    secret = secrets.token_urlsafe(32)
    now = int(time.time())
    with store._locked():
        data = store._read()
        _expire(data, now)
        pending = [r for r in data["requests"] if r["status"] == "pending"]
        req = next((r for r in pending if r["host"] == host and r["name"] == name), None)
        if req is None:
            if len(pending) >= store.MAX_PENDING:
                store._write(data)
                raise store.TooMany(f"FormCite already holds {store.MAX_PENDING} pairing requests waiting for a person; try again after some are answered or expire.")
            req = {"id": "req_" + secrets.token_hex(6), "host": host, "name": name, "created": now, "expires": now + store.EXPIRY_SECONDS, "status": "pending"}
            data["requests"].append(req)
        req["scope"] = scope
        req["secret_hash"] = store.digest(secret)
        store._write(data)
    return {"request_id": req["id"], "secret": secret, "status": "pending", "expires_at": store.stamp(req["expires"])}


def listing(everything: bool = False) -> list[dict[str, Any]]:
    with store._locked():
        data = store._read()
        _expire(data, int(time.time()))
        store._write(data)
    reqs = data["requests"] if everything else [r for r in data["requests"] if r["status"] == "pending"]
    return [public(r) for r in reversed(reqs)]


def _decide(request_id: str, status: str, scope: Any = None) -> dict[str, Any]:
    now = int(time.time())
    with store._locked():
        data = store._read()
        _expire(data, now)
        req = next((r for r in data["requests"] if r["id"] == request_id), None)
        if req is None:
            store._write(data)
            raise NotFound(f"pairing request {request_id}")
        if req["status"] != "pending":
            store._write(data)
            raise Invalid(f"The pairing request {request_id} is {req['status']}, so it can no longer be answered.")
        req["status"] = status
        if status == "approved":
            req["scope"] = store.scope_of(scope or req["scope"])
            req["expires"] = now + store.EXPIRY_SECONDS
        store._write(data)
    return public(req)


def approve(request_id: str, scope: Any = None) -> dict[str, Any]:
    return _decide(request_id, "approved", scope)


def deny(request_id: str) -> dict[str, Any]:
    return _decide(request_id, "denied")


def withdraw(request_id: str) -> dict[str, Any]:
    now = int(time.time())
    with store._locked():
        data = store._read()
        _expire(data, now)
        req = next((r for r in data["requests"] if r["id"] == request_id), None)
        if req is None:
            store._write(data)
            raise NotFound(f"pairing request {request_id}")
        if req["status"] != "approved" or req.get("token_id"):
            store._write(data)
            raise Invalid(f"The pairing request {request_id} is {req['status']}, so its approval cannot be withdrawn.")
        req["status"] = "denied"
        store._write(data)
    return public(req)


SAY = {
    "pending": "Waiting for a person to approve or deny this request in FormCite.",
    "denied": "The person who uses FormCite denied this request.",
    "expired": "This request expired before it was collected; ask again.",
    "delivered": "The token for this request was already handed out once and is not shown again.",
}


def collect(request_id: str, secret: str | None) -> dict[str, Any]:
    now = int(time.time())
    with store._locked():
        data = store._read()
        _expire(data, now)
        req = next((r for r in data["requests"] if r["id"] == request_id), None)
        if req is None:
            store._write(data)
            raise NotFound(f"pairing request {request_id}")
        if not secret or not hmac.compare_digest(req.get("secret_hash", ""), store.digest(secret)):
            store._write(data)
            raise WrongSecret("The pairing secret is missing or does not match this request.")
        if req["status"] != "approved":
            store._write(data)
            return {"request_id": req["id"], "status": req["status"], "detail": SAY[req["status"]]}
        rec, token = store._new_token(data, req["host"], req["name"], req["scope"])
        req["status"] = "delivered"
        req["token_id"] = rec["id"]
        store._write(data)
    return {"request_id": req["id"], "status": "approved", "token": token, **{k: v for k, v in store.public_token(rec).items() if k != "revoked"}}
