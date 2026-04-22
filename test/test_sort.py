import pytest

@pytest.mark.asyncio
async def test_tweets_sort_by_popular(client):
    response = await client.get("/api/tweets?sort=popular", headers={"api-key": "test"})
    assert response.status_code == 200
    data = response.json()
    
    tweets = data["tweets"]
    if len(tweets) > 1:
        likes_counts = [len(t["likes"]) for t in tweets]
        assert likes_counts == sorted(likes_counts, reverse=True)

@pytest.mark.asyncio
async def test_tweets_sort_by_newest(client):
    response = await client.get("/api/tweets?sort=newest", headers={"api-key": "test"})
    assert response.status_code == 200