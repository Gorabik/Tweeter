import pytest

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
async def test_delete_tweet(client):
    response = await client.post(
        "/api/tweets",
        headers={"api-key": "test", "Content-Type": "application/json"},
        json={"tweet_data": "На удаление", "tweet_media_ids": []}
    )
    tweet_id = response.json()["tweet_id"]

    response = await client.delete(f"/api/tweets/{tweet_id}", headers={"api-key": "test"})
    assert response.status_code == 200
    assert response.json()["result"] is True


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
async def test_unlike_tweet(client):
    response = await client.delete("/api/tweets/1/likes", headers={"api-key": "test"})
    assert response.status_code == 200
    assert response.json()["result"] is True