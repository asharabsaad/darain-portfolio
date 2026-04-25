from pydantic import BaseModel


class VideoOut(BaseModel):
    id: int
    title: str
    tag: str
    filename: str
    created_at: str

    @property
    def url(self) -> str:
        return f"/uploads/{self.filename}"
