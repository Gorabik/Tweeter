import pytest

@pytest.mark.asyncio
async def test_tweets_sort_by_popular(client):
    t1 = await client.post(
        "/api/tweets",
        headers={"api-key": "test"},
        json={"tweet_data": "t1"}
    )
    t2 = await client.post(
        "/api/tweets",
        headers={"api-key": "test"},
        json={"tweet_data": "t2"}
    )

    id1 = t1.json()["tweet_id"]
    id2 = t2.json()["tweet_id"]

    await client.post(f"/api/tweets/{id2}/likes", headers={"api-key": "test"})
    await client.post(f"/api/tweets/{id2}/likes", headers={"api-key": "test1"})

    res = await client.get("/api/tweets?sort=popular")
    tweets = res.json()["tweets"]

    assert len(tweets[0]["likes"]) >= len(tweets[1]["likes"])

@pytest.mark.asyncio
async def test_tweets_sort_by_newest(client):
    await client.post("/api/tweets", headers={"api-key": "test"}, json={"tweet_data": "1"})
    await client.post("/api/tweets", headers={"api-key": "test"}, json={"tweet_data": "2"})

    res = await client.get("/api/tweets?sort=newest")
    tweets = res.json()["tweets"]

    assert tweets[0]["id"] > tweets[1]["id"]


@pytest.mark.asyncio
async def test_sort_oldest_order(client):
    await client.post("/api/tweets", headers={"api-key": "test"}, json={"tweet_data": "1"})
    await client.post("/api/tweets", headers={"api-key": "test"}, json={"tweet_data": "2"})

    res = await client.get("/api/tweets?sort=oldest")
    tweets = res.json()["tweets"]

    assert tweets[0]["id"] < tweets[1]["id"]

@pytest.mark.asyncio
async def test_sort_default_branch(client):
    await client.post("/api/tweets", headers={"api-key": "test"}, json={"tweet_data": "1"})
    await client.post("/api/tweets", headers={"api-key": "test"}, json={"tweet_data": "2"})

    res = await client.get("/api/tweets?sort=random")
    tweets = res.json()["tweets"]

    assert tweets[0]["id"] > tweets[1]["id"]

@pytest.mark.asyncio
async def test_tweets_include_likes_structure(client):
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

    assert isinstance(tweets[0]["likes"], list)
    assert "user_id" in tweets[0]["likes"][0]