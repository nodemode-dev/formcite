import os
import re
import subprocess
import sys
from pathlib import Path

from app.core import child_env
from app.services.library import detail as library_detail
from app.services.library import session
from app.store import attachments, files
from app.store.errors import Invalid, NotFound

FORMPDF_ENV = "FORMCITE_FORMPDF_APP"
FORMPDF_BUNDLES = (Path("/Applications/FormPDF.app"), Path.home() / "Applications" / "FormPDF.app")
HANDOFF_WAIT = 2.0
WEB_URL = re.compile(r"^(?:https?://[^/\s]+|mailto:[^\s]+)", re.IGNORECASE)
NOT_PDF = "only a PDF is handed to FormPDF, so FormCite opened the file in the system viewer."
NOT_STORED = "a linked file lives outside the library, so FormCite does not hand it to another app and opened it in the system viewer."
NOT_FOUND = "FormPDF was not found on this computer, so FormCite opened the file in the system viewer."
FAILED = "FormPDF did not take the file ({why}), so FormCite opened it in the system viewer."


def formpdf_install() -> str | None:
    given = os.environ.get(FORMPDF_ENV, "").strip()
    if given and Path(given).exists():
        return given
    for bundle in FORMPDF_BUNDLES:
        if bundle.is_dir():
            return str(bundle)
    return None


def stored_path(attachment_id: str) -> Path:
    with session() as (lib, conn):
        found = attachments.get(conn, attachment_id)
        path = files.abs_path(lib, found)
    if not path.is_file():
        raise NotFound(f"the file of attachment {attachment_id} is not on this computer")
    return path


def stored_pdf(attachment_id: str) -> Path:
    with session() as (_, conn):
        found = attachments.get(conn, attachment_id)
    path = stored_path(attachment_id)
    if found.get("mime") != "application/pdf" and path.suffix.lower() != ".pdf":
        raise Invalid(f"attachment {attachment_id} is not a PDF")
    return path


def open_url(url: str) -> dict:
    url = url.strip()
    if not WEB_URL.match(url) or any(ch in url for ch in "\r\n\t "):
        raise Invalid("only an http, https or mailto address is opened")
    argv = None if sys.platform.startswith("win") else (["open", url] if sys.platform == "darwin" else ["xdg-open", url])
    try:
        if argv is None:
            os.startfile(url)
        else:
            subprocess.Popen(argv, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True, env=child_env.for_system())
    except (OSError, AttributeError) as exc:
        raise Invalid(f"the web browser could not be started: {exc}") from exc
    return {"url": url}


def system_argv(path: Path) -> list[str] | None:
    if sys.platform == "darwin":
        return ["open", str(path)]
    if sys.platform.startswith("win"):
        return None
    return ["xdg-open", str(path)]


def open_system(path: Path) -> None:
    argv = system_argv(path)
    try:
        if argv is None:
            os.startfile(str(path))
            return
        subprocess.Popen(argv, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True, env=child_env.for_system())
    except (OSError, AttributeError) as exc:
        raise Invalid(f"the system viewer could not be started: {exc}") from exc


def formpdf_argv(install: str, path: Path) -> list[str]:
    if sys.platform == "darwin" and Path(install).is_dir():
        return ["open", "-a", install, str(path)]
    return [install, str(path)]


def open_arxiv(item_id: str) -> dict:
    from app.services import fulltext

    with session() as (_, conn):
        found = fulltext.links(library_detail(conn, item_id))
    url = found["arxiv_url"]
    if not url:
        raise NotFound("this item has no arXiv identifier")
    argv = None if sys.platform.startswith("win") else (["open", url] if sys.platform == "darwin" else ["xdg-open", url])
    try:
        if argv is None:
            os.startfile(url)
        else:
            subprocess.Popen(argv, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True, env=child_env.for_system())
    except (OSError, AttributeError) as exc:
        raise Invalid(f"the web browser could not be started: {exc}") from exc
    return {"id": item_id, "url": url}


def hand_to_formpdf(install: str, path: Path) -> str | None:
    try:
        proc = subprocess.Popen(
            formpdf_argv(install, path), stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True,
            env=child_env.for_system(),
        )
    except (OSError, ValueError) as exc:
        return str(exc)
    try:
        code = proc.wait(timeout=HANDOFF_WAIT)
    except subprocess.TimeoutExpired:
        return None
    return None if code == 0 else f"it exited with code {code}"


def open_attachment(attachment_id: str) -> dict:
    with session() as (lib, conn):
        linked = attachments.get(conn, attachment_id)["mode"] == "link"
    path = stored_path(attachment_id)
    install = formpdf_install()
    reason = ""
    used = False
    if install is None:
        reason = NOT_FOUND
    elif linked:
        reason = NOT_STORED
    elif path.suffix.lower() != ".pdf":
        reason = NOT_PDF
    else:
        why = hand_to_formpdf(install, path)
        used = why is None
        reason = "" if used else FAILED.format(why=why)
    if not used:
        open_system(path)
    return {
        "id": attachment_id,
        "path": str(path),
        "opened_with": "formpdf" if used else "system",
        "formpdf": {"found": install is not None, "path": install, "used": used, "reason": reason},
    }
