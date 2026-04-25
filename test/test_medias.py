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
                files={"file": ("test.jpg", f, "image/jpeg")},
            )

        assert response.status_code == 200
        data = response.json()
        assert data["result"] is True
        assert "media_id" in data
        assert "media_url" in data

    finally:
        if os.path.exists(test_file_path):
            os.remove(test_file_path)
