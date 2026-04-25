import os
import uuid
import aiofiles
from fastapi import APIRouter, UploadFile, File, Form, Header, HTTPException, Depends

from db.database import get_conn

router = APIRouter(prefix="/admin")

UPLOADS_DIR = os.path.join(os.path.dirname(__file__), "..", "..", "uploads")
ALLOWED_TYPES = {"video/mp4", "video/webm", "video/quicktime", "video/x-msvideo"}
ADMIN_KEY = os.getenv("ADMIN_KEY", "admin123")


def require_admin(x_admin_key: str = Header(...)):
    if x_admin_key != ADMIN_KEY:
        raise HTTPException(status_code=401, detail="Invalid admin key")


@router.get("/videos", dependencies=[Depends(require_admin)])
def admin_list_videos():
    with get_conn() as conn:
        rows = conn.execute(
            "SELECT id, title, tag, filename, created_at FROM videos ORDER BY created_at DESC"
        ).fetchall()
    return [dict(row) for row in rows]


@router.post("/upload", dependencies=[Depends(require_admin)])
async def upload_video(
    title: str = Form(...),
    tag: str = Form(...),
    file: UploadFile = File(...),
):
    if file.content_type not in ALLOWED_TYPES:
        raise HTTPException(status_code=400, detail="Only video files are allowed (mp4, webm, mov, avi)")

    ext = os.path.splitext(file.filename or "video.mp4")[1] or ".mp4"
    filename = f"{uuid.uuid4().hex}{ext}"
    dest = os.path.join(UPLOADS_DIR, filename)

    os.makedirs(UPLOADS_DIR, exist_ok=True)
    async with aiofiles.open(dest, "wb") as f:
        while chunk := await file.read(1024 * 1024):
            await f.write(chunk)

    with get_conn() as conn:
        conn.execute(
            "INSERT INTO videos (title, tag, filename) VALUES (?, ?, ?)",
            (title, tag, filename),
        )
        conn.commit()

    return {"message": "Uploaded", "filename": filename, "url": f"/uploads/{filename}"}


@router.delete("/videos/{video_id}", dependencies=[Depends(require_admin)])
def delete_video(video_id: int):
    with get_conn() as conn:
        row = conn.execute("SELECT filename FROM videos WHERE id = ?", (video_id,)).fetchone()
        if not row:
            raise HTTPException(status_code=404, detail="Video not found")

        filepath = os.path.join(UPLOADS_DIR, row["filename"])
        if os.path.exists(filepath):
            os.remove(filepath)

        conn.execute("DELETE FROM videos WHERE id = ?", (video_id,))
        conn.commit()

    return {"message": "Deleted"}
