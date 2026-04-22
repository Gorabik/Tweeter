import os
import uuid
from typing import Optional

from database.database import async_session, engine, get_db
from fastapi import (
    APIRouter,
    Depends,
    FastAPI,
    File,
    Header,
    HTTPException,
    Request,
    UploadFile,
)
from fastapi.responses import FileResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from models.models import Base, Follows, Likes, Media, Tweet, User, tweet_media
from sqlalchemy import asc, desc, func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import aliased, selectinload

router = APIRouter()

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

LikeUser = aliased(User)
Author = aliased(User)

from contextlib import asynccontextmanager

@asynccontextmanager
async def lifespan(app: FastAPI):
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


    async with async_session() as db:
        result = await db.execute(select(User).where(User.api_key == "test"))
        user = result.scalar_one_or_none()

        if not user:
            db.add(User(username="user", api_key="test"))
            await db.commit()

    async with async_session() as db:
        result = await db.execute(select(User).where(User.api_key == "test1"))
        user = result.scalar_one_or_none()

        if not user:
            db.add(User(username="user1", api_key="test1"))
            await db.commit()
    yield

app = FastAPI(lifespan=lifespan)

app.mount(
    "/static", StaticFiles(directory=os.path.join(BASE_DIR, "static")), 
    name="static"
)
templates = Jinja2Templates(directory=os.path.join(BASE_DIR, "templates"))
app.mount(
    "/css",
    StaticFiles(directory=os.path.join(BASE_DIR, "templates", "css")),
    name="css",
)
app.mount(
    "/js", StaticFiles(directory=os.path.join(BASE_DIR, "templates", "js")), 
    name="js"
)
async def get_current_user(
    api_key: str = Header(...), db: AsyncSession = Depends(get_db)
) -> User:
    print(f"Received api_key: {api_key}")
    result = await db.execute(select(User).where(User.api_key == api_key))
    user = result.scalar_one_or_none()
    print(f"Found user: {user}")
    if not user:
        raise HTTPException(status_code=401, detail="Invalid API key")

    return user


@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    return templates.TemplateResponse(
        request=request, name="index.html", context={"request": request}
    )


@router.post("/medias")
async def upload_media(
    file: UploadFile = File(...), db: AsyncSession = Depends(get_db)
):

    upload_dir = os.path.join(BASE_DIR, "static", "media")
    os.makedirs(upload_dir, exist_ok=True)
    

    filename_raw = file.filename or "unnamed"
    ext = os.path.splitext(filename_raw)[1].lower()

    
    allowed_exts = {".jpg", ".jpeg", ".png", ".gif", ".mp4", ".mov"}
    if ext not in allowed_exts:
        raise HTTPException(status_code=400, detail=f"Unsupported file type: {ext}")
    
    filename = f"{uuid.uuid4()}{ext}"

    path = os.path.join(upload_dir, filename)

    with open(path, "wb") as f:
        f.write(await file.read())

    relative_path = f"static/media/{filename}"

    media = Media(file_path=relative_path)
    db.add(media)
    await db.commit()
    await db.refresh(media)

    return {"result": True, "media_id": media.id, 
            "media_url": f"/{relative_path}"}


@router.delete("/tweets/{tweet_id}")
async def delete_tweet(
    tweet_id: int,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(Tweet).where(Tweet.id == tweet_id))
    tweet = result.scalar_one_or_none()

    if not tweet:
        return {
            "result": False,
            "error_type": "NotFound",
            "error_message": "Tweet not found",
        }
    if tweet.user_id != user.id:
        return {
            "result": False,
            "error_type": "PermissionError",
            "error_message": "Not your tweet",
        }

    await db.delete(tweet)
    await db.commit()

    return {"result": True}


@router.post("/tweets/{tweet_id}/likes")
async def like_tweet(
    tweet_id: int,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(Likes).where(Likes.user_id == user.id, Likes.tweet_id == tweet_id)
    )

    existing = result.scalar_one_or_none()

    if existing:
        return {"result": True}
    like = Likes(user_id=user.id, tweet_id=tweet_id)
    db.add(like)
    await db.commit()



@router.delete("/tweets/{tweet_id}/likes")
async def unlike_tweet(
    tweet_id: int,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(Likes).where(Likes.user_id == user.id, 
                            Likes.tweet_id == tweet_id)
    )
    like = result.scalar_one_or_none()

    if not like:
        return {"result": True}

    await db.delete(like)
    await db.commit()

    return {"result": True}


@router.post("/users/{user_id}/follow")
async def follow_user(
    user_id: int,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    print(f"FOLLOW CLICK: {user.id} -> {user_id}")

    result = await db.execute(
        select(Follows).where(
            Follows.follower_id == user.id, Follows.following_id == user_id
        )
    )
    existing = result.scalar_one_or_none()

    if not existing:
        db.add(Follows(follower_id=user.id, following_id=user_id))
        await db.commit()

    return {"result": True, "is_following": True}


@router.delete("/users/{user_id}/follow")
async def unfollow_user(
    user_id: int,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    print(f"UNFOLLOW CLICK: {user.id} -> {user_id}")

    result = await db.execute(
        select(Follows).where(
            Follows.follower_id == user.id, Follows.following_id == user_id
        )
    )
    follow = result.scalar_one_or_none()

    if follow:
        await db.delete(follow)
        await db.commit()

    return {"result": True, "is_following": False}


@router.get("/users/me")
async def get_me(
    user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)
):
    followers_result = await db.execute(
        select(User)
        .join(Follows, Follows.follower_id == User.id)
        .where(Follows.following_id == user.id)
    )

    following_result = await db.execute(
        select(User)
        .join(Follows, Follows.following_id == User.id)
        .where(Follows.follower_id == user.id)
    )

    followers = followers_result.scalars().all()
    following = following_result.scalars().all()

    return {
        "result": True,
        "user": {
            "id": user.id,
            "username": user.username,
            "followers": [{"id": u.id, 
                           "username": u.username} for u in followers],
            "following": [{"id": u.id, 
                           "username": u.username} for u in following],
        },
    }


@app.get("/favicon.ico")
async def favicon():
    return FileResponse(os.path.join(BASE_DIR, "templates", "favicon.ico"))


@router.post("/tweets")
async def create_tweet(
    request: Request,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    data = await request.json()
    tweet_data = data.get("tweet_data")
    tweet_media_ids = data.get("tweet_media_ids", [])

    if not tweet_data:
        raise HTTPException(status_code=400, 
                            detail="Missing tweet_data")

    tweet = Tweet(text=tweet_data, user_id=user.id)
    db.add(tweet)
    await db.commit()

    if tweet_media_ids:
        for media_id in tweet_media_ids:
            result = await db.execute(select(Media).where(Media.id == media_id))
            media = result.scalar_one_or_none()
            if media:
                await db.execute(
                    tweet_media.insert().values(tweet_id=tweet.id, 
                                                media_id=media.id)
                )

        await db.commit()

    await db.refresh(tweet)

    return {"result": True, "tweet_id": tweet.id}


@router.get("/tweets")
async def get_tweets(
    db: AsyncSession = Depends(get_db),
    sort: Optional[str] = "popular",
):
    query = select(Tweet, Author).join(Author, 
                                       Author.id == Tweet.user_id)

    if sort == "oldest":
        query = query.order_by(asc(Tweet.id))
    elif sort == "popular":
        query = (
            query.outerjoin(Likes, Likes.tweet_id == Tweet.id)
            .group_by(Tweet.id, Tweet.text, Tweet.user_id, Author.id, 
                      Author.username)
            .order_by(desc(func.count(Likes.id)))
        )
    else:
        query = query.order_by(desc(Tweet.id))

    query = query.options(selectinload(Tweet.attachments))

    result = await db.execute(query)
    tweets = result.all()

    response_tweets = []
    for tweet, author in tweets:
        likes_result = await db.execute(
            select(Likes, User)
            .join(User, User.id == Likes.user_id)
            .where(Likes.tweet_id == tweet.id)
        )
        likes = [
            {"user_id": like.user_id, "username": user.username}
            for like, user in likes_result
        ]

        response_tweets.append(
            {
                "id": tweet.id,
                "content": tweet.text,
                "author": {"id": author.id, "username": author.username},
                "attachments": [f"/{m.file_path}" for m in tweet.attachments],
                "likes": likes,
            }
        )

    return {"result": True, "tweets": response_tweets}


@router.get("/users/{user_id}")
async def get_user_profile(
    user_id: int,
    db: AsyncSession = Depends(get_db),
    api_key: Optional[str] = Header(None),
):

    current_user = None
    if api_key:
        result = await db.execute(select(User).where(User.api_key == api_key))
        current_user = result.scalar_one_or_none()

    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()

    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    followers_result = await db.execute(
        select(User)
        .join(Follows, Follows.follower_id == User.id)
        .where(Follows.following_id == user_id)
    )
    followers = followers_result.scalars().all()

    following_result = await db.execute(
        select(User)
        .join(Follows, Follows.following_id == User.id)
        .where(Follows.follower_id == user_id)
    )
    following = following_result.scalars().all()

    is_following = False
    if current_user:
        is_following = any(f.id == current_user.id for f in followers)

    followers_list = [{"id": u.id, "username": u.username} for u in followers]
    following_list = [{"id": u.id, "username": u.username} for u in following]

    tweets_result = await db.execute(
        select(Tweet).where(Tweet.user_id == user_id).order_by(Tweet.id.desc())
    )
    tweets = tweets_result.scalars().all()

    response_tweets = [
        {
            "id": t.id,
            "content": t.text,
            "author": {"id": user.id, "username": user.username},
        }
        for t in tweets
    ]

    return {
        "result": True,
        "user": {
            "id": user.id,
            "username": user.username,
            "followers": followers_list,
            "following": following_list,
            "is_following": is_following,
        },
        "tweets": response_tweets
    }

app.include_router(router, prefix="/api", tags=["api"])
