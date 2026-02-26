from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse
import os
from pathlib import Path

router = APIRouter()

# Path to images directory (relative to backend directory)
IMAGES_DIR = Path(__file__).parent.parent.parent / "images"


@router.get("/images/{filename}")
def get_image(filename: str):
    """
    Serve an image file by filename.

    Example: /api/images/2f092496-dee5-43c1-b79c-098eb242ba91.jpeg
    """
    # Security: prevent directory traversal
    if ".." in filename or "/" in filename or "\\" in filename:
        raise HTTPException(status_code=400, detail="Invalid filename")

    image_path = IMAGES_DIR / filename

    if not image_path.exists():
        raise HTTPException(status_code=404, detail="Image not found")

    if not image_path.is_file():
        raise HTTPException(status_code=400, detail="Invalid file")

    # Determine content type
    content_type = "image/jpeg"

    return FileResponse(
        path=image_path,
        media_type=content_type,
        filename=filename
    )
