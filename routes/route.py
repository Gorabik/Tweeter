from contextlib import asynccontextmanager
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from models.models import Likes, Tweet, Follows, Post
from fastapi import FastAPI, Depends, HTTPException
from database.database import get_db, Base, engine
from schemas.scheme import PostOut, PostCreate
from prometheus_fastapi_instrumentator import Instrumentator

@asynccontextmanager
async def lifespan(app: FastAPI):
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    print("Database created")
    yield
    await engine.dispose()
    print("Connection closed")

app = FastAPI(
    version="1.0.0",
    lifespan=lifespan
)
Instrumentator().instrument(app).expose(app)

@app.post("/post", response_model=PostOut, status_code=201, summary="Создание поста",
    description="Создаем пост пользователя")
async def create_post(post_data: PostCreate, db: AsyncSession = Depends(get_db)):
    new_post = Post(
        id=post_data.text,
        text=post_data.text,
        likes=0,
        views=0
    )
    db.add(new_post)
    await db.commit()
    await db.refresh(new_post)
    return new_post

@app.delete("/tweets/{tweet_id}")
async def delete_tweet(tweet_id: int, user_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(Tweet).where(
            Tweet.id == tweet_id,
            Tweet.user_id == user_id
        )
    )
    tweet = result.scalar_one_or_none()
    if not tweet:
        return {404: "tweet not found"}
    db.delete(tweet)
    db.commit()
    return {"message": "deleted"}

@app.post("/follow")
async def follow(user_id: int, target_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Follows).where(
        Follows.follower_id == user_id,
        Follows.following_id == target_id
        )
    )
    if not result:
        return {"message": "already following"}
    if user_id == target_id:
        return {"error": "cannot follow yourself"}
    new_follow = Follows(
    follower_id=user_id,
    following_id=target_id
)

    db.add(new_follow)

@app.delete("/unfollow")
def unfollow(user_id: int, target_id: int, db: AsyncSession = Depends(get_db)):
    follow = db.query(Follows).filter(
        Follows.follower_id == user_id,
        Follows.following_id == target_id
    ).first()
    if user_id == target_id:
        return {"error": "cannot follow yourself"}
    db.delete(follow)
    db.commit()
    return {"message": "unfollowed"}

@app.post("/tweets/{tweet_id}/like")
async def like_tweet(
    tweet_id: int,
    user_id: int,
    db: AsyncSession = Depends(get_db)
):
    result = await db.execute(
        select(Likes).where(
            Likes.user_id == user_id,
            Likes.tweet_id == tweet_id
        )
    )
    existing = result.scalar_one_or_none()

    if existing:
        return {"message": "already liked"}

    like = Likes(user_id=user_id, tweet_id=tweet_id)

    db.add(like)
    await db.commit()

    return {"message": "liked"}

@app.delete("/tweets/{tweet_id}/like")
async def unlike(
    tweet_id: int,
    user_id: int,
    db: AsyncSession = Depends(get_db)
):
    result = await db.execute(
        select(Likes).where(
            Likes.user_id == user_id,
            Likes.tweet_id == tweet_id
        )
    )
    like = result.scalar_one_or_none()

    if not like:
        raise HTTPException(404, "not liked")

    await db.delete(like)
    await db.commit()

    return {"message": "unliked"}


@app.get("/feed")
async def get_feed(user_id: int, db: AsyncSession = Depends(get_db)):
    following_result = await db.execute(
        select(Follows.following_id).where(
            Follows.follower_id == user_id
        )
    )
    following_ids = following_result.scalars().all()

    result = await db.execute(
        select(
            Tweet,
            func.count(Likes.id).label("likes")
        )
        .join(Likes, Likes.tweet_id == Tweet.id, isouter=True)
        .where(Tweet.user_id.in_(following_ids))
        .group_by(Tweet.id)
        .order_by(func.count(Likes.id).desc())
    )
    tweets = result.all()
    return [
        {
            "id": t.id,
            "text": t.text,
            "user_id": t.user_id,
            "likes": l
        }
        for t, l in tweets
    ]
