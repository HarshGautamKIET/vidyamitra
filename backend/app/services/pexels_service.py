import httpx
from app.config import settings

PEXELS_SEARCH_URL = "https://api.pexels.com/v1/search"


async def search_images(topic: str, per_page: int = 2) -> list[dict]:
    """Search Pexels for images matching a topic."""
    headers = {"Authorization": settings.pexels_api_key}
    params = {"query": topic, "per_page": per_page, "orientation": "landscape"}

    async with httpx.AsyncClient(timeout=10) as client:
        response = await client.get(PEXELS_SEARCH_URL, headers=headers, params=params)
        if response.status_code != 200:
            return []
        photos = response.json().get("photos", [])

    return [
        {
            "image_url": photo.get("src", {}).get("large", ""),
            "photographer": photo.get("photographer", ""),
        }
        for photo in photos
    ]
