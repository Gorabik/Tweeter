from pydantic import BaseModel


class UserCreate(BaseModel):
    username: str


class PostCreate(BaseModel):
    user_id: int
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
