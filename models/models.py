from typing import List

from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from database.database import Base

    
class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True)
    username = Column(String, unique=True)
    api_key = Column(String, unique=True, index=True)

class Post(Base):
    __tablename__ = "posts"
    id = Column(Integer, primary_key=True, index=True)
    text = Column(String)
    user_id = Column(String)
    likes = Column(Integer, default=0)
    views = Column(Integer, default=0)



class Tweet(Base):
    __tablename__ = "tweets"
    id = Column(Integer, primary_key=True)
    text = Column(String)
    image = Column(String)
    user_id = Column(Integer, ForeignKey("users.id"))
    created_at = Column(DateTime)

class Media(Base):
    __tablename__ = "media"
    id = Column(Integer, primary_key=True)
    file_path = Column(String, nullable=False)

class Likes(Base):
    __tablename__ = "likes"
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    tweet_id = Column(Integer, ForeignKey("tweets.id"))


class Follows(Base):
    __tablename__ = "follows"
    id = Column(Integer, primary_key=True)
    follower_id = Column(Integer, ForeignKey("users.id"))
    following_id = Column(Integer, ForeignKey("users.id"))

