import gzip
import json
import socket
import time
import urllib.error
import urllib.parse
import urllib.request
from typing import Any

from app.core.config import APP_TITLE, VERSION
from app.net import calllog, pace, services, switches
from app.net.errors import NetworkError, NetworkOff, RemoteNotFound
from app.store.errors import Invalid, NotFound

USER_AGENT = f"{APP_TITLE}/{VERSION} (+https://github.com/nodemode-dev/formcite)"
MAX_BYTES = 5 * 1024 * 1024
MAX_REDIRECTS = 3
REDIRECTS = (301, 302, 303, 307, 308)


def user_agent() -> str:
    contact = switches.contact()
    if not contact:
        return USER_AGENT
    return f"{APP_TITLE}/{VERSION} (+https://github.com/nodemode-dev/formcite; mailto:{contact})"


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


_OPENER = urllib.request.build_opener(_NoRedirect)


def _check_url(service: services.Service, url: str) -> urllib.parse.SplitResult:
    parts = urllib.parse.urlsplit(url)
    if parts.scheme != "https":
        raise Invalid(f"{service.name}: FormCite only calls https addresses, not {url!r}.")
    if (parts.hostname or "").lower() != service.host:
        raise Invalid(f"{service.name}: the address {url!r} is not on its registered host {service.host}.")
    return parts


def _with_params(url: str, params: dict | None) -> str:
    if not params:
        return url
    query = urllib.parse.urlencode([(k, v) for k, v in params.items() if v is not None], doseq=True)
    return url + ("&" if "?" in url else "?") + query


def _read(response, limit: int = MAX_BYTES) -> bytes:
    too_big = f"the answer was larger than {limit // (1024 * 1024)} MB, so FormCite stopped reading it"
    declared = response.headers.get("Content-Length") or ""
    if declared.isdigit() and int(declared) > limit:
        raise NetworkError(too_big)
    body = response.read(limit + 1)
    if len(body) > limit:
        raise NetworkError(too_big)
    if (response.headers.get("Content-Encoding") or "").lower() == "gzip":
        body = gzip.decompress(body)
        if len(body) > limit:
            raise NetworkError(too_big)
    return body


def _with_status(exc: Exception, status: int) -> Exception:
    exc.status = status
    return exc


def _request(service_name: str, url: str, params: dict | None, headers: dict | None, timeout: float, accept: str, limit: int = MAX_BYTES) -> tuple[bytes, str]:
    service = services.get(service_name)
    url = _with_params(url, params)
    _check_url(service, url)
    switches.check(service.name)
    pace.wait_turn(service.name, service.interval)
    sent = {"User-Agent": user_agent(), "Accept": accept, "Accept-Encoding": "gzip"}
    sent.update(headers or {})
    started = time.monotonic()
    status: int | None = None
    try:
        body, charset, status = _call(service, url, sent, timeout, limit)
    except (Invalid, NotFound) as exc:
        calllog.record(service.name, url, status=status or getattr(exc, "status", None), error=str(exc), ms=(time.monotonic() - started) * 1000)
        raise
    calllog.record(service.name, url, status=status, error=None, ms=(time.monotonic() - started) * 1000)
    return body, charset


def _next_url(service: services.Service, url: str, location: str | None) -> str:
    if not location:
        raise NetworkError(f"{service.name} sent a redirect without an address.")
    target = urllib.parse.urljoin(url, location)
    parts = urllib.parse.urlsplit(target)
    if parts.scheme != "https":
        raise NetworkError(f"{service.name} redirected to an address that is not https, so FormCite stopped.")
    if (parts.hostname or "").lower() not in services.hosts():
        raise NetworkError(f"{service.name} redirected to {parts.hostname}, a host no FormCite service declares, so FormCite stopped.")
    landed = services.by_host((parts.hostname or "").lower())
    if landed and not any(switches.service_enabled(s.name) for s in landed):
        name = landed[0].name
        raise NetworkOff(
            f"{service.name} redirected to {name}, which is switched off in FormCite, so FormCite stopped. "
            f"Turn it on with ./formcite cli network enable {name}."
        )
    return target


def _call(service: services.Service, url: str, sent: dict, timeout: float, limit: int = MAX_BYTES) -> tuple[bytes, str, int]:
    for _ in range(MAX_REDIRECTS + 1):
        try:
            return _once(service, url, sent, timeout, limit)
        except urllib.error.HTTPError as exc:
            if exc.code not in REDIRECTS:
                raise _from_status(service, exc) from None
            url = _next_url(service, url, exc.headers.get("Location"))
            exc.close()
    raise NetworkError(f"{service.name} redirected more than {MAX_REDIRECTS} times, so FormCite stopped.")


def _from_status(service: services.Service, exc: urllib.error.HTTPError) -> Exception:
    if exc.code == 404:
        return _with_status(RemoteNotFound(f"{service.name} has no record at that address (404)."), 404)
    return _with_status(NetworkError(f"{service.name} answered with status {exc.code} {exc.reason}."), exc.code)


def _once(service: services.Service, url: str, sent: dict, timeout: float, limit: int = MAX_BYTES) -> tuple[bytes, str, int]:
    request = urllib.request.Request(url, headers=sent, method="GET")
    try:
        with _OPENER.open(request, timeout=timeout) as response:
            return _read(response, limit), response.headers.get_content_charset() or "utf-8", response.status
    except urllib.error.HTTPError as exc:
        if exc.code in REDIRECTS:
            raise
        raise _from_status(service, exc) from None
    except (socket.timeout, TimeoutError):
        raise NetworkError(f"{service.name} did not answer within {timeout:g} seconds.") from None
    except urllib.error.URLError as exc:
        if isinstance(exc.reason, socket.gaierror):
            raise NetworkError(f"FormCite could not reach {service.name}: the host name {service.host} could not be found. Check the connection.") from None
        if isinstance(exc.reason, (socket.timeout, TimeoutError)):
            raise NetworkError(f"{service.name} did not answer within {timeout:g} seconds.") from None
        if "Tunnel connection failed" in str(exc.reason):
            raise NetworkError(f"FormCite could not reach {service.name}: the proxy could not connect to {service.host}, which may not exist or may be down.") from None
        raise NetworkError(f"FormCite could not reach {service.name} at {service.host}: {exc.reason}.") from None
    except NetworkError as exc:
        raise NetworkError(f"{service.name}: {exc}.") from None
    except (OSError, EOFError) as exc:
        raise NetworkError(f"The connection to {service.name} failed: {exc}.") from None


def fetch_text(service: str, url: str, *, params: dict | None = None, headers: dict | None = None, timeout: float = 10.0) -> str:
    body, charset = _request(service, url, params, headers, timeout, "text/plain, */*")
    try:
        return body.decode(charset, errors="replace")
    except LookupError:
        return body.decode("utf-8", errors="replace")


def fetch_bytes(service: str, url: str, *, limit: int, accept: str = "*/*", timeout: float = 60.0) -> bytes:
    body, _ = _request(service, url, None, None, timeout, accept, limit)
    return body


def fetch_json(service: str, url: str, *, params: dict | None = None, headers: dict | None = None, timeout: float = 10.0) -> Any:
    body, charset = _request(service, url, params, headers, timeout, "application/json")
    try:
        return json.loads(body.decode(charset if charset else "utf-8", errors="replace"))
    except (ValueError, LookupError):
        raise NetworkError(f"{service} answered, but not with JSON FormCite could read.") from None
