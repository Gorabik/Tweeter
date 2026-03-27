from pydantic import BaseModel


class PostCreate(BaseModel):
    text: str


class PostOut(BaseModel):
    id: int
    text: str
    likes: int

    class Config:
        from_attributes = True


class TweetCreate(BaseModel):
    text: str


class TweetOut(BaseModel):
    id: int
    text: str
    likes: int

    class Config:
        from_attributes = True