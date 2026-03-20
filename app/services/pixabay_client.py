"""
Pixabay client — search and download royalty-free music and sound effects.
Uses the Pixabay Audio API.
"""

import logging
from pathlib import Path

import httpx

from app.config import settings

logger = logging.getLogger(__name__)

PIXABAY_API_BASE = "https://pixabay.com/api/"


async def search_music(
    query: str = "",
    category: str = "",
    min_duration: int = 0,
    max_duration: int = 0,
    per_page: int = 10,
) -> list[dict]:
    """
    Search Pixabay for music tracks.

    Args:
        query: Search term (e.g., "upbeat corporate")
        category: Filter by category (e.g., "backgrounds", "beats")
        min_duration: Minimum duration in seconds
        max_duration: Maximum duration in seconds
        per_page: Results per page (max 200)

    Returns:
        List of track dicts with id, title, url, duration, tags, preview_url
    """
    logger.warning(
        "Pixabay free API has no audio endpoint — search_music() is stubbed. "
        "Use local music files in storage/music/ instead."
    )
    return []


async def download_music(url: str, output_path: Path) -> Path:
    """
    Download a music file from Pixabay.

    Args:
        url: Direct download URL
        output_path: Where to save the file

    Returns:
        Path to the downloaded file
    """
    output_path.parent.mkdir(parents=True, exist_ok=True)

    async with httpx.AsyncClient(timeout=60.0, follow_redirects=True) as client:
        resp = await client.get(url)
        resp.raise_for_status()
        output_path.write_bytes(resp.content)

    logger.info(f"Downloaded music to {output_path}")
    return output_path


async def search_and_download_background_music(
    topic: str,
    video_id: int,
    duration_hint: int = 60,
) -> Path | None:
    """
    Search for appropriate background music based on the video topic
    and download the best match.

    Args:
        topic: Video topic for search context
        video_id: Video ID for organizing files
        duration_hint: Approximate video duration in seconds

    Returns:
        Path to downloaded music file, or None if not found/available
    """
    if not settings.pixabay_api_key:
        logger.info("No Pixabay API key, skipping music download")
        return None

    # Build search queries based on topic
    search_terms = [
        f"{topic} background music",
        "corporate background",
        "ambient background",
    ]

    for term in search_terms:
        tracks = await search_music(
            query=term,
            min_duration=max(30, duration_hint - 30),
            per_page=5,
        )
        if tracks:
            # Pick the first suitable track
            track = tracks[0]
            download_url = track.get("download_url")
            if download_url:
                output_dir = settings.music_dir
                output_dir.mkdir(parents=True, exist_ok=True)
                output_path = output_dir / f"pixabay_{track['id']}.mp3"

                if not output_path.exists():
                    try:
                        await download_music(download_url, output_path)
                        return output_path
                    except Exception as e:
                        logger.error(f"Failed to download music: {e}")
                        continue
                else:
                    return output_path

    logger.info("No suitable background music found on Pixabay")
    return None
