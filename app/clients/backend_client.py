import httpx

from app.core.config import settings
from app.schemas.category import LeafCategory


async def fetch_leaf_categories() -> list[LeafCategory]:
    url = f"{settings.backend_base_url}/api/categories"
    async with httpx.AsyncClient(timeout=10) as client:
        response = await client.get(url)
        response.raise_for_status()

    roots = response.json()
    return [
        LeafCategory(id=child["id"], name=child["name"])
        for root in roots
        for child in root.get("children", [])
    ]
