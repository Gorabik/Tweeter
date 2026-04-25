import pytest

from models.models import Tweet

def get_headers(api_key: str):
    return {"api-key": api_key}

@pytest.mark.asyncio
async def test_create_tweet(client):
    response = await client.post(
        "/api/tweets",
        headers={"api-key": "test", "Content-Type": "application/json"},
        json={"tweet_data": "Тестовый твит", "tweet_media_ids": []}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["result"] is True
    assert "tweet_id" in data

@pytest.mark.asyncio
async def test_create_tweet_with_media(client):
    with open("test_image.jpg", "wb") as f:
        f.write(b"fake image data")
    
    with open("test_image.jpg", "rb") as f:
        response = await client.post(
            "/api/medias",
            headers={"api-key": "test"},
            files={"file": ("test.jpg", f, "image/jpeg")}
        )
    assert response.status_code == 200
    media_id = response.json()["media_id"]
    
 
    response = await client.post(
        "/api/tweets",
        headers={"api-key": "test", "Content-Type": "application/json"},
        json={"tweet_data": "Твит с картинкой", "tweet_media_ids": [media_id]}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["result"] is True

@pytest.mark.asyncio
async def test_get_tweets(client):
    response = await client.get("/api/tweets", headers={"api-key": "test"})
    assert response.status_code == 200
    data = response.json()
    assert data["result"] is True
    assert "tweets" in data
    assert isinstance(data["tweets"], list)


@pytest.mark.asyncio
async def test_delete_tweet_not_found(client):
    res = await client.delete(
        "/api/tweets/999999",
        headers={"api-key": "test"}
    )

    data = res.json()
    assert data["result"] is False
    assert data["error_type"] == "NotFound"

@pytest.mark.asyncio
async def test_delete_tweet_not_owner(client):
   
    create = await client.post(
        "/api/tweets",
        headers={"api-key": "test"},
        json={"tweet_data": "my tweet"}
    )
    tweet_id = create.json()["tweet_id"]

   
    res = await client.delete(
        f"/api/tweets/{tweet_id}",
        headers={"api-key": "test1"}
    )

    data = res.json()
    assert data["result"] is False
    assert data["error_type"] == "PermissionError"

@pytest.mark.asyncio
async def test_delete_tweet_success(client):
    create = await client.post(
        "/api/tweets",
        headers={"api-key": "test"},
        json={"tweet_data": "to delete"}
    )
    tweet_id = create.json()["tweet_id"]

    res = await client.delete(
        f"/api/tweets/{tweet_id}",
        headers={"api-key": "test"}
    )

    assert res.json()["result"] is True


    tweets = await client.get("/api/tweets")
    assert all(t["id"] != tweet_id for t in tweets.json()["tweets"])


@pytest.mark.asyncio
async def test_like_per_user(client):
    
    response = await client.post(
        "/api/tweets",
        headers=get_headers("test"),
        json={"tweet_data": "hello"}
    )
    tweet_id = response.json()["tweet_id"]

    
    res1 = await client.post(
        f"/api/tweets/{tweet_id}/likes",
        headers=get_headers("test")
    )
    assert res1.status_code == 200

    
    res2 = await client.post(
        f"/api/tweets/{tweet_id}/likes",
        headers=get_headers("test")
    )
    assert res2.status_code == 200

    
    tweets = await client.get("/api/tweets")
    likes = tweets.json()["tweets"][0]["likes"]

    assert len(likes) == 1

@pytest.mark.asyncio
async def test_like_from_different_users(client):
    response = await client.post(
        "/api/tweets",
        headers=get_headers("test"),
        json={"tweet_data": "post"}
    )
    tweet_id = response.json()["tweet_id"]
    await client.post(
        f"/api/tweets/{tweet_id}/likes",
        headers=get_headers("test")
    )
    await client.post(
        f"/api/tweets/{tweet_id}/likes",
        headers=get_headers("test1")
    )
    tweets = await client.get("/api/tweets")
    likes = tweets.json()["tweets"][0]["likes"]
    assert len(likes) == 2

@pytest.mark.asyncio
async def test_create_tweet_without_text(client):
    response = await client.post(
        "/api/tweets",
        headers={"api-key": "test"},
        json={}
    )
    assert response.status_code == 400


@pytest.mark.asyncio
async def test_unlike_without_like(client):
    response = await client.delete(
        "/api/tweets/1/likes",
        headers={"api-key": "test"}
    )

    assert response.json()["result"] is True


@pytest.mark.asyncio
async def test_tweets_with_likes(client):
    create = await client.post(
        "/api/tweets",
        headers={"api-key": "test"},
        json={"tweet_data": "like test"}
    )
    tweet_id = create.json()["tweet_id"]

    await client.post(
        f"/api/tweets/{tweet_id}/likes",
        headers={"api-key": "test"}
    )

    res = await client.get("/api/tweets")
    tweets = res.json()["tweets"]

    assert len(tweets[0]["likes"]) >= 1

@pytest.mark.asyncio
async def test_create_tweet_with_invalid_media(client):
    res = await client.post(
        "/api/tweets",
        headers={"api-key": "test"},
        json={
            "tweet_data": "bad media",
            "tweet_media_ids": [999999]
        }
    )

    assert res.status_code == 200
    
@pytest.mark.asyncio
async def test_delete_other_user_tweet_returns_permission_error(client, user, db_session):
    tweet = Tweet(
    text="Чужой твит", 
    user_id=user.id,
    image="")            
    db_session.add(tweet)
    await db_session.commit()
    await db_session.refresh(tweet)

    response = await client.delete(f"/api/tweets/{tweet.id}", headers={"api-key": "test"})
    
    assert response.status_code == 200
    data = response.json()
    assert data["result"] is False
    assert data["error_type"] == "PermissionError"
    assert data["error_message"] == "Not your tweet"

@pytest.mark.asyncio
async def test_create_tweet_empty_media_list(client):
    res = await client.post(
        "/api/tweets",
        headers={"api-key": "test"},
        json={"tweet_data": "empty media", "tweet_media_ids": []}
    )

    assert res.status_code == 200

@pytest.mark.asyncio
async def test_tweet_full_structure(client):
    create = await client.post(
        "/api/tweets",
        headers={"api-key": "test"},
        json={"tweet_data": "full"}
    )

    res = await client.get("/api/tweets")
    tweet = res.json()["tweets"][0]

    assert "id" in tweet
    assert "content" in tweet
    assert "author" in tweet
    assert "attachments" in tweet
    assert "likes" in tweet

    assert "id" in tweet["author"]
    assert "username" in tweet["author"]

@pytest.mark.asyncio
async def test_unlike_tweet(client):
    create = await client.post(
        "/api/tweets",
        headers={"api-key": "test"},
        json={"tweet_data": "test"}
    )
    tweet_id = create.json()["tweet_id"]

    await client.post(
        f"/api/tweets/{tweet_id}/likes",
        headers={"api-key": "test"}
    )

    res = await client.delete(
        f"/api/tweets/{tweet_id}/likes",
        headers={"api-key": "test"}
    )

    assert res.json()["result"] is True