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


# Includes root categories too (unlike fetch_leaf_categories) — a root
# categoryId gets aggregated into all its children by products.service.ts.
async def fetch_categories() -> list[LeafCategory]:
    url = f"{settings.backend_base_url}/api/categories"
    async with httpx.AsyncClient(timeout=10) as client:
        response = await client.get(url)
        response.raise_for_status()

    roots = response.json()
    return [
        LeafCategory(id=node["id"], name=node["name"])
        for root in roots
        for node in [root, *root.get("children", [])]
    ]


# Same public, unauthenticated GET the frontend's search page uses — no
# X-Internal-Api-Key needed here (that header is only for calls INTO
# fleazo-ai, see core/security.py).
async def search_listings(params: dict) -> list[dict]:
    url = f"{settings.backend_base_url}/api/products"
    # Chat replies show a short row of results, not a full paginated grid.
    query = {"limit": 6, **params}
    async with httpx.AsyncClient(timeout=10) as client:
        response = await client.get(url, params=query)
        response.raise_for_status()

    return response.json()["data"]


async def fetch_provinces() -> list[dict]:
    url = f"{settings.backend_base_url}/api/locations/provinces"
    async with httpx.AsyncClient(timeout=10) as client:
        response = await client.get(url)
        response.raise_for_status()

    return response.json()


async def fetch_membership_plans() -> list[dict]:
    url = f"{settings.backend_base_url}/api/membership/plans"
    async with httpx.AsyncClient(timeout=10) as client:
        response = await client.get(url)
        response.raise_for_status()

    return response.json()
