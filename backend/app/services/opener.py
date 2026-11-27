import os
import subprocess
import sys
from pathlib import Path

from app.services.library import session
from app.store import attachments, files
from app.store.errors import Invalid, NotFound

FORMPDF_ENV = "FORMCITE_FORMPDF_APP"
FORMPDF_BUNDLES = (Path("/Applications/FormPDF.app"), Path.home() / "Applications" / "FormPDF.app")
NO_HANDOFF = (
    "FormPDF has no way yet to take a file from another app: its open-path route needs FormPDF's own window key, "
    "so FormCite opened the file in the system viewer."
)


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
        subprocess.Popen(argv, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
    except (OSError, AttributeError) as exc:
        raise Invalid(f"the system viewer could not be started: {exc}") from exc


def open_attachment(attachment_id: str) -> dict:
    path = stored_path(attachment_id)
    install = formpdf_install()
    open_system(path)
    return {
        "id": attachment_id,
        "path": str(path),
        "opened_with": "system",
        "formpdf": {"found": install is not None, "path": install, "used": False, "reason": NO_HANDOFF},
    }
