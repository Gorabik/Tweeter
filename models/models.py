from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from database.database import Base


class Post(Base):
    __tablename__ = "Users"

id = Column(Integer, primary_key=True)
username = Column(String)

class Tweet(Base):
    __tablename__ = "Tweets"
    id = Column(Integer, primary_key=True)
    text = Column(String)
    image = Column(String)
    user_id = Column(Integer, ForeignKey("Users.id"))
    created_at = Column(DateTime)

class Likes(Base):
    __tablename__ = "Likes"
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("Users.id"))
    tweet_id = Column(Integer, ForeignKey("Tweets.id"))

class Follows(Base):
    __tablename__ = "Follows"
    id = Column(Integer, primary_key=True)
    follower_id = Column(Integer, ForeignKey("Tweets.id"))
    following_id = Column(Integer, ForeignKey("Tweets.id"))


