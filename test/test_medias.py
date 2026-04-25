import pytest
import os

@pytest.mark.asyncio
async def test_upload_media(client):
    test_file_path = "test_upload.jpg"

    try:
        with open(test_file_path, "wb") as f:
            f.write(b"fake image content")

        with open(test_file_path, "rb") as f:
            response = await client.post(
                "/api/medias",
                headers={"api-key": "test"},
                files={"file": ("test.jpg", f, "image/jpeg")}
            )

        assert response.status_code == 200
        data = response.json()
        assert data["result"] is True
        assert "media_id" in data
        assert "media_url" in data

    finally:
        if os.path.exists(test_file_path):
            os.remove(test_file_path)

@pytest.mark.asyncio
async def test_tweet_with_like_and_media(client):
    files = {"file": ("test.jpg", b"fake", "image/jpeg")}
    media = await client.post("/api/medias", files=files)
    media_id = media.json()["media_id"]

    create = await client.post(
        "/api/tweets",
        headers={"api-key": "test"},
        json={
            "tweet_data": "combo test",
            "tweet_media_ids": [media_id]
        }
    )
    tweet_id = create.json()["tweet_id"]

    await client.post(
        f"/api/tweets/{tweet_id}/likes",
        headers={"api-key": "test"}
    )

    res = await client.get("/api/tweets")
    tweets = res.json()["tweets"]

    assert len(tweets[0]["likes"]) >= 1
    assert len(tweets[0]["attachments"]) >= 1


@pytest.mark.asyncio
async def test_tweet_with_media(client):
    files = {"file": ("test.jpg", b"fake", "image/jpeg")}
    media = await client.post("/api/medias", files=files)
    media_id = media.json()["media_id"]

    await client.post(
        "/api/tweets",
        headers={"api-key": "test"},
        json={
            "tweet_data": "with media",
            "tweet_media_ids": [media_id]
        }
    )

    res = await client.get("/api/tweets")
    tweets = res.json()["tweets"]

    assert len(tweets[0]["attachments"]) >= 1

@pytest.mark.asyncio
async def test_create_tweet_without_media(client):
    res = await client.post(
        "/api/tweets",
        headers={"api-key": "test"},
        json={"tweet_data": "no media"}
    )

    assert res.status_code == 200


@pytest.mark.asyncio
async def test_tweet_with_invalid_media(client):
    res = await client.post(
        "/api/tweets",
        headers={"api-key": "test"},
        json={
            "tweet_data": "test",
            "tweet_media_ids": [999999]
        }
    )

    assert res.status_code == 200

@pytest.mark.asyncio
async def test_tweet_with_multiple_media(client):
    files = {"file": ("test.jpg", b"fake", "image/jpeg")}
    
    m1 = await client.post("/api/medias", files=files)
    m2 = await client.post("/api/medias", files=files)

    ids = [m1.json()["media_id"], m2.json()["media_id"]]

    await client.post(
        "/api/tweets",
        headers={"api-key": "test"},
        json={
            "tweet_data": "multi",
            "tweet_media_ids": ids
        }
    )

    res = await client.get("/api/tweets")
    tweets = res.json()["tweets"]

    assert len(tweets[0]["attachments"]) >= 2

    
@pytest.mark.asyncio
async def test_upload_invalid_file(client):
    files = {"file": ("test.txt", b"fake content", "text/plain")}
    
    response = await client.post("/api/medias", files=files)
    
    assert response.status_code == 400
    assert "Unsupported file type" in response.text