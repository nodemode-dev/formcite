import os
import re
import tempfile
from pathlib import Path

from fastapi import APIRouter, HTTPException, Request
from fastapi.concurrency import run_in_threadpool

from app.routers.identify import _run
from app.services import identify as svc

GROUP = "upload"
router = APIRouter(prefix="/library", tags=[GROUP])

MAX_BYTES = 100 * 1024 * 1024
MAGIC = b"%PDF-"
SAFE = re.compile(r"[^A-Za-z0-9._ -]+")


def _safe_name(name: str) -> str:
    base = SAFE.sub("_", Path(name.replace("\\", "/")).name).strip(" .")[:120]
    stem = base[:-4] if base.lower().endswith(".pdf") else base
    return (stem or "dropped") + ".pdf"


@router.post("/identify/upload")
async def identify_upload(request: Request, name: str = "dropped.pdf") -> dict:
    declared = request.headers.get("content-length", "")
    if declared.isdigit() and int(declared) > MAX_BYTES:
        raise HTTPException(413, f"The file is larger than {MAX_BYTES // (1024 * 1024)} MB")
    folder = tempfile.mkdtemp(prefix="formcite-upload-")
    target = os.path.join(folder, _safe_name(name))
    try:
        size = 0
        head = b""
        with open(target, "wb") as out:
            async for chunk in request.stream():
                if not chunk:
                    continue
                size += len(chunk)
                if size > MAX_BYTES:
                    raise HTTPException(413, f"The file is larger than {MAX_BYTES // (1024 * 1024)} MB")
                if len(head) < len(MAGIC):
                    head += chunk[: len(MAGIC) - len(head)]
                    if len(head) >= len(MAGIC) and head != MAGIC:
                        raise HTTPException(415, "Only PDF files can be identified")
                out.write(chunk)
        if head != MAGIC:
            raise HTTPException(415, "Only PDF files can be identified")
        return await run_in_threadpool(_run, svc.identify_file, target, attach="copy", on_duplicate="skip", add=True)
    finally:
        try:
            os.remove(target)
        except OSError:
            pass
        try:
            os.rmdir(folder)
        except OSError:
            pass
