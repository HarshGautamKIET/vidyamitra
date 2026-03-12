import httpx
from app.config import settings

NEWS_URL = "https://newsapi.org/v2/top-headlines"
EXCHANGE_URL = "https://v6.exchangerate-api.com/v6/{key}/latest/USD"


async def get_news(domain: str = "technology", page_size: int = 5) -> list[dict]:
    """Fetch top headlines filtered by domain keyword."""
    params = {
        "q": domain,
        "pageSize": page_size,
        "language": "en",
        "apiKey": settings.news_api_key,
    }
    async with httpx.AsyncClient(timeout=10) as client:
        response = await client.get(NEWS_URL, params=params)
        if response.status_code != 200:
            return []
        articles = response.json().get("articles", [])

    return [
        {
            "title": a.get("title", ""),
            "source": a.get("source", {}).get("name", ""),
            "published_at": a.get("publishedAt", ""),
            "url": a.get("url", ""),
            "description": a.get("description", ""),
        }
        for a in articles
    ]


async def get_exchange_rates() -> dict:
    """Fetch latest exchange rates relative to USD."""
    url = EXCHANGE_URL.format(key=settings.exchange_api_key)
    async with httpx.AsyncClient(timeout=10) as client:
        response = await client.get(url)
        if response.status_code != 200:
            return {}
        data = response.json()

    return {
        "base": "USD",
        "rates": data.get("conversion_rates", {}),
        "last_updated": data.get("time_last_update_utc", ""),
    }
