from fastapi import APIRouter
from db.database import get_conn

router = APIRouter()


@router.get("/api/videos")
def list_videos():
    with get_conn() as conn:
        rows = conn.execute(
            "SELECT id, title, tag, filename, created_at FROM videos ORDER BY created_at DESC"
        ).fetchall()
    return [
        {
            "id": row["id"],
            "title": row["title"],
            "tag": row["tag"],
            "url": f"/uploads/{row['filename']}",
            "created_at": row["created_at"],
        }
        for row in rows
    ]
