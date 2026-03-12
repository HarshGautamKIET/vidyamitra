import httpx
from app.config import settings

YOUTUBE_SEARCH_URL = "https://www.googleapis.com/youtube/v3/search"


async def search_videos(topic: str, max_results: int = 3) -> list[dict]:
    """Search YouTube for educational videos matching a topic."""
    params = {
        "part": "snippet",
        "q": f"{topic} tutorial",
        "type": "video",
        "maxResults": max_results,
        "key": settings.youtube_api_key,
        "relevanceLanguage": "en",
        "videoEmbeddable": "true",
    }
    async with httpx.AsyncClient(timeout=10) as client:
        response = await client.get(YOUTUBE_SEARCH_URL, params=params)
        if response.status_code != 200:
            return []
        items = response.json().get("items", [])

    results = []
    for item in items:
        video_id = item["id"].get("videoId", "")
        snippet = item.get("snippet", {})
        results.append(
            {
                "video_id": video_id,
                "title": snippet.get("title", ""),
                "channel": snippet.get("channelTitle", ""),
                "thumbnail": snippet.get("thumbnails", {}).get("high", {}).get("url", ""),
                "url": f"https://www.youtube.com/watch?v={video_id}",
            }
        )
    return results
