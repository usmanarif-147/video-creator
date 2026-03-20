"""
Image fetcher — searches and downloads images from Pexels API.
"""

import logging
from pathlib import Path

import httpx

from app.config import settings

logger = logging.getLogger(__name__)

PEXELS_SEARCH_URL = "https://api.pexels.com/v1/search"


async def search_pexels(query: str, per_page: int = 3) -> list[dict]:
    """Search Pexels for landscape images."""
    if not settings.pexels_api_key or settings.pexels_api_key.startswith("your_"):
        logger.warning("No valid Pexels API key set — skipping image search")
        return []

    headers = {"Authorization": settings.pexels_api_key}
    params = {
        "query": query,
        "per_page": per_page,
        "orientation": "landscape",
        "size": "large",
    }

    async with httpx.AsyncClient(timeout=30) as client:
        resp = await client.get(PEXELS_SEARCH_URL, headers=headers, params=params)
        resp.raise_for_status()
        data = resp.json()

    photos = data.get("photos", [])
    return [
        {
            "id": p["id"],
            "url": p["src"]["large2x"],  # ~1920px wide
            "photographer": p["photographer"],
        }
        for p in photos
    ]


async def download_image(url: str, dest: Path) -> Path:
    """Download an image to the destination path."""
    async with httpx.AsyncClient(timeout=60) as client:
        resp = await client.get(url)
        resp.raise_for_status()
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_bytes(resp.content)
    return dest


async def fetch_images_for_scenes(video_id: int, scenes) -> None:
    """Fetch images from Pexels for each scene and update scene records."""
    from app.database import SessionLocal

    db = SessionLocal()
    try:
        for scene in scenes:
            scene_dir = settings.images_dir / str(video_id) / str(scene.scene_number)
            scene_dir.mkdir(parents=True, exist_ok=True)

            keywords = scene.keywords or "abstract background"
            # For multi_image style, fetch more images
            count = 4 if scene.visual_style == "multi_image" else 1

            photos = await search_pexels(keywords, per_page=count)
            downloaded = []

            for i, photo in enumerate(photos):
                ext = ".jpg"
                dest = scene_dir / f"image_{i}{ext}"
                try:
                    await download_image(photo["url"], dest)
                    downloaded.append(str(dest))
                except Exception as e:
                    logger.error(f"Failed to download image for scene {scene.scene_number}: {e}")

            # Update scene in DB
            from app.models import Scene as SceneModel
            db_scene = db.query(SceneModel).filter(SceneModel.id == scene.id).first()
            if db_scene:
                db_scene.image_list = downloaded
                db.commit()
    finally:
        db.close()
