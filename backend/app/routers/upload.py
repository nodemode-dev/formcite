from fastapi import APIRouter

GROUP = "upload"
router = APIRouter(prefix="/library", tags=[GROUP])
