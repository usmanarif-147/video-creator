"""
Music API — search, preview, and manage background music tracks.
"""

from pathlib import Path

from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel, Field

from app.config import settings
from app.services.music_manager import get_available_tracks

router = APIRouter()


class MusicTrackOut(BaseModel):
    filename: str = Field(..., description="Track filename")
    path: str = Field(..., description="Path to the track file")
    size_mb: float = Field(..., description="File size in MB")


class PixabaySearchResult(BaseModel):
    id: int
    title: str
    duration: int = 0
    tags: str = ""
    preview_url: str = ""
    user: str = ""


class MusicSearchResponse(BaseModel):
    tracks: list[PixabaySearchResult] = []
    message: str = ""


@router.get("/tracks", response_model=list[MusicTrackOut])
def list_local_tracks():
    """List all locally available background music tracks."""
    tracks = get_available_tracks()
    return [
        MusicTrackOut(
            filename=t.name,
            path=str(t),
            size_mb=round(t.stat().st_size / (1024 * 1024), 2),
        )
        for t in tracks
    ]


@router.get("/search", response_model=MusicSearchResponse)
async def search_pixabay_music(
    query: str = Query("background music", description="Search query"),
    per_page: int = Query(10, ge=1, le=50, description="Results per page"),
):
    """Search Pixabay for royalty-free music tracks."""
    if not settings.pixabay_api_key:
        return MusicSearchResponse(
            tracks=[],
            message="Pixabay API key not configured. Add PIXABAY_API_KEY to .env",
        )

    from app.services.pixabay_client import search_music

    results = await search_music(query=query, per_page=per_page)
    tracks = [
        PixabaySearchResult(
            id=r["id"],
            title=r["title"],
            duration=r["duration"],
            tags=r["tags"],
            preview_url=r["preview_url"],
            user=r["user"],
        )
        for r in results
    ]
    return MusicSearchResponse(tracks=tracks, message=f"Found {len(tracks)} tracks")


@router.post("/download/{track_id}")
async def download_pixabay_track(
    track_id: int,
    download_url: str = Query(..., description="Direct download URL from search results"),
):
    """Download a Pixabay music track to local storage."""
    if not settings.pixabay_api_key:
        raise HTTPException(status_code=400, detail="Pixabay API key not configured")

    from app.services.pixabay_client import download_music

    output_dir = settings.music_dir
    output_dir.mkdir(parents=True, exist_ok=True)
    output_path = output_dir / f"pixabay_{track_id}.mp3"

    try:
        await download_music(download_url, output_path)
        return {
            "message": "Track downloaded successfully",
            "path": str(output_path),
            "filename": output_path.name,
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Download failed: {str(e)}")


@router.delete("/tracks/{filename}")
def delete_track(filename: str):
    """Delete a local music track."""
    track_path = settings.music_dir / filename
    if not track_path.exists():
        raise HTTPException(status_code=404, detail="Track not found")

    # Safety: ensure the path is within music_dir
    if not str(track_path.resolve()).startswith(str(settings.music_dir.resolve())):
        raise HTTPException(status_code=400, detail="Invalid path")

    track_path.unlink()
    return {"message": f"Deleted {filename}"}
