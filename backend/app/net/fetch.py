import http.client
import json
import socket
import ssl
import time
import urllib.error
import urllib.parse
import urllib.request
import zlib
from typing import Any, Callable

from app.core.config import APP_TITLE, VERSION
from app.net import calllog, pace, services, switches, tls
from app.net.errors import NetworkError, NetworkOff, RemoteNotFound
from app.store.errors import Invalid, NotFound

USER_AGENT = f"{APP_TITLE}/{VERSION} (+https://github.com/nodemode-dev/formcite)"
MAX_BYTES = 5 * 1024 * 1024
CHUNK = 1024 * 1024
MAX_REDIRECTS = 3
REDIRECTS = (301, 302, 303, 307, 308)
RETRIES = 2
RETRY_STATUS = (429, 503)
BACKOFF_SECONDS = 4.0
MOST_WAIT_SECONDS = 20.0


def _backoff(exc: Exception, attempt: int) -> float:
    said = str(getattr(exc, "retry_after", "") or "").strip()
    wait = float(said) if said.isdigit() else BACKOFF_SECONDS * (2 ** attempt)
    return min(wait, MOST_WAIT_SECONDS)


def user_agent() -> str:
    contact = switches.contact()
    if not contact:
        return USER_AGENT
    return f"{APP_TITLE}/{VERSION} (+https://github.com/nodemode-dev/formcite; mailto:{contact})"


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


_OPENER = urllib.request.build_opener(_NoRedirect, urllib.request.HTTPSHandler(context=tls.context()))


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
        inflate = zlib.decompressobj(16 + zlib.MAX_WBITS)
        try:
            body = inflate.decompress(body, limit + 1)
        except zlib.error as exc:
            raise NetworkError(f"the answer was not gzip FormCite could read ({exc})") from None
        if len(body) > limit or inflate.unconsumed_tail:
            raise NetworkError(too_big)
    return body


def _stream_to(path: str, limit: int, want_type: str, deadline: float) -> Callable[[Any], int]:
    def read(response) -> int:
        too_big = f"the file was larger than {limit // (1024 * 1024)} MB, so FormCite stopped reading it"
        got_type = (response.headers.get_content_type() or "").lower()
        if want_type and got_type != want_type:
            raise NetworkError(f"the answer was {got_type or 'of no stated type'}, not {want_type}")
        if (response.headers.get("Content-Encoding") or "identity").lower() != "identity":
            raise NetworkError("the answer came compressed although FormCite asked for it plain")
        declared = response.headers.get("Content-Length") or ""
        if declared.isdigit() and int(declared) > limit:
            raise NetworkError(too_big)
        total = 0
        with open(path, "wb") as handle:
            while True:
                if time.monotonic() > deadline:
                    raise NetworkError("the download did not finish in time, so FormCite stopped it")
                chunk = response.read1(CHUNK)
                if not chunk:
                    if declared.isdigit() and total != int(declared):
                        raise NetworkError(f"the download stopped early, after {total} of {declared} bytes")
                    return total
                total += len(chunk)
                if total > limit:
                    raise NetworkError(too_big)
                handle.write(chunk)

    return read


def _with_status(exc: Exception, status: int) -> Exception:
    exc.status = status
    return exc


def _request(
    service_name: str,
    url: str,
    params: dict | None,
    headers: dict | None,
    timeout: float,
    accept: str,
    read: Callable[[Any], Any] | None = None,
    hosts: tuple[str, ...] | None = None,
) -> tuple[Any, str]:
    service = services.get(service_name)
    url = _with_params(url, params)
    _check_url(service, url)
    switches.check(service.name)
    sent = {"User-Agent": user_agent(), "Accept": accept, "Accept-Encoding": "gzip" if read is None else "identity"}
    sent.update(headers or {})
    status: int | None = None
    for attempt in range(RETRIES + 1):
        pace.wait_turn(service.pace_key, service.interval)
        started = time.monotonic()
        hops: list[str] = [url]
        try:
            body, charset, status = _call(service, url, sent, timeout, read or _read, hosts, hops)
            break
        except (Invalid, NotFound) as exc:
            calllog.record(service.name, hops[-1], status=status or getattr(exc, "status", None), error=str(exc), ms=(time.monotonic() - started) * 1000)
            if attempt >= RETRIES or getattr(exc, "status", None) not in RETRY_STATUS:
                raise
            pace.hold(service.pace_key, _backoff(exc, attempt))
    calllog.record(service.name, hops[-1], status=status, error=None, ms=(time.monotonic() - started) * 1000)
    return body, charset


def _next_url(service: services.Service, url: str, location: str | None, hosts: tuple[str, ...] | None = None) -> str:
    if not location:
        raise NetworkError(f"{service.name} sent a redirect without an address.")
    target = urllib.parse.urljoin(url, location)
    parts = urllib.parse.urlsplit(target)
    if parts.scheme != "https":
        raise NetworkError(f"{service.name} redirected to an address that is not https, so FormCite stopped.")
    if hosts is not None and (parts.hostname or "").lower() not in hosts:
        raise NetworkError(f"{service.name} redirected to {parts.hostname}, which is not a host this call may reach, so FormCite stopped.")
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


def _call(
    service: services.Service, url: str, sent: dict, timeout: float, read: Callable[[Any], Any], hosts: tuple[str, ...] | None, hops: list[str]
) -> tuple[Any, str, int]:
    for _ in range(MAX_REDIRECTS + 1):
        try:
            return _once(service, url, sent, timeout, read)
        except urllib.error.HTTPError as exc:
            if exc.code not in REDIRECTS:
                raise _from_status(service, exc) from None
            url = _next_url(service, url, exc.headers.get("Location"), hosts)
            hops.append(url)
            exc.close()
    raise NetworkError(f"{service.name} redirected more than {MAX_REDIRECTS} times, so FormCite stopped.")


def _from_status(service: services.Service, exc: urllib.error.HTTPError) -> Exception:
    if exc.code == 404:
        return _with_status(RemoteNotFound(f"{service.name} has no record at that address (404)."), 404)
    failed = _with_status(NetworkError(f"{service.name} answered with status {exc.code} {exc.reason}."), exc.code)
    failed.retry_after = exc.headers.get("Retry-After") if exc.headers else None
    return failed


def _once(service: services.Service, url: str, sent: dict, timeout: float, read: Callable[[Any], Any]) -> tuple[Any, str, int]:
    request = urllib.request.Request(url, headers=sent, method="GET")
    try:
        with _OPENER.open(request, timeout=timeout) as response:
            return read(response), response.headers.get_content_charset() or "utf-8", response.status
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
        if isinstance(exc.reason, ssl.SSLCertVerificationError):
            if not tls.roots():
                raise NetworkError(f"FormCite could not reach {service.name}: {tls.no_roots_message(service.host)}") from None
            said = getattr(exc.reason, "verify_message", "") or str(exc.reason)
            raise NetworkError(f"FormCite could not reach {service.name}: the certificate of {service.host} could not be verified ({said}).") from None
        if "Tunnel connection failed" in str(exc.reason):
            raise NetworkError(f"FormCite could not reach {service.name}: the proxy could not connect to {service.host}, which may not exist or may be down.") from None
        raise NetworkError(f"FormCite could not reach {service.name} at {service.host}: {exc.reason}.") from None
    except NetworkError as exc:
        raise NetworkError(f"{service.name}: {exc}.") from None
    except (OSError, EOFError) as exc:
        raise NetworkError(f"The connection to {service.name} failed: {exc}.") from None
    except http.client.HTTPException as exc:
        raise NetworkError(f"The connection to {service.name} broke off: {exc!r}.") from None


def fetch_text(service: str, url: str, *, params: dict | None = None, headers: dict | None = None, timeout: float = 10.0) -> str:
    body, charset = _request(service, url, params, headers, timeout, "text/plain, */*")
    try:
        return body.decode(charset, errors="replace")
    except LookupError:
        return body.decode("utf-8", errors="replace")


def fetch_to_file(
    service: str, url: str, path: str, *, limit: int, want_type: str, hosts: tuple[str, ...], timeout: float = 30.0, total: float = 120.0
) -> int:
    reader = _stream_to(path, limit, want_type, time.monotonic() + total)
    size, _ = _request(service, url, None, None, timeout, want_type or "*/*", reader, hosts)
    return size


def fetch_json(service: str, url: str, *, params: dict | None = None, headers: dict | None = None, timeout: float = 10.0) -> Any:
    body, charset = _request(service, url, params, headers, timeout, "application/json")
    try:
        return json.loads(body.decode(charset if charset else "utf-8", errors="replace"))
    except (ValueError, LookupError):
        raise NetworkError(f"{service} answered, but not with JSON FormCite could read.") from None
