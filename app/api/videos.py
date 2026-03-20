import shutil
from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from redis import Redis
from rq import Queue

from app.config import settings
from app.database import get_db
from app.models import Video, Script
from app.schemas import VideoOut

router = APIRouter()


def _get_queue() -> Queue:
    return Queue(connection=Redis.from_url(settings.redis_url))


@router.post("/{video_id}/generate", summary="Start video generation", description="Queue the video for generation. The worker will: generate TTS audio per scene → clone voice → assemble scenes with effects → add background music → export 1080p MP4. Track progress via the status endpoint.")
async def generate_video(video_id: int, db: Session = Depends(get_db)):
    """Start video generation (queued job)."""
    video = db.query(Video).filter(Video.id == video_id).first()
    if not video:
        raise HTTPException(status_code=404, detail="Video not found")

    if video.status not in ("images_ready", "failed"):
        raise HTTPException(
            status_code=400,
            detail=f"Cannot generate video in status '{video.status}'. Images must be approved first.",
        )

    video.status = "generating"
    video.progress = 0
    video.error_message = None
    db.commit()

    q = _get_queue()
    q.enqueue("app.services.video_assembler.assemble_video_job", video_id, job_timeout=1800)

    return {"message": "Video generation started", "video_id": video.id}


@router.get("/{video_id}/status", response_model=VideoOut, summary="Check video status", description="Returns the current status and progress (0-100%) of the video. Status flow: pending → fetching_images → images_ready → generating → completed/failed.")
async def video_status(video_id: int, db: Session = Depends(get_db)):
    """Check video generation progress."""
    video = db.query(Video).filter(Video.id == video_id).first()
    if not video:
        raise HTTPException(status_code=404, detail="Video not found")
    return video


@router.get("/{video_id}/download", summary="Download video", description="Download the final MP4 file. Only available when status is 'completed'.")
async def download_video(video_id: int, db: Session = Depends(get_db)):
    """Download the final .mp4 file."""
    video = db.query(Video).filter(Video.id == video_id).first()
    if not video:
        raise HTTPException(status_code=404, detail="Video not found")

    if video.status != "completed" or not video.output_path:
        raise HTTPException(status_code=400, detail="Video is not ready for download")

    path = Path(video.output_path)
    if not path.exists():
        raise HTTPException(status_code=404, detail="Video file not found on disk")

    return FileResponse(
        path=str(path),
        media_type="video/mp4",
        filename=f"video_{video_id}.mp4",
    )


@router.get("", response_model=list[VideoOut], summary="List all videos", description="List all video projects, newest first.")
async def list_videos(db: Session = Depends(get_db)):
    """List all video projects."""
    return db.query(Video).order_by(Video.created_at.desc()).all()


@router.delete("/{video_id}", summary="Delete video project", description="Delete a video project, its script, scenes, and all associated files (images, audio, output video).")
async def delete_video(video_id: int, db: Session = Depends(get_db)):
    """Delete a video project and its files."""
    video = db.query(Video).filter(Video.id == video_id).first()
    if not video:
        raise HTTPException(status_code=404, detail="Video not found")

    # Clean up files
    for dir_path in [
        settings.images_dir / str(video_id),
        settings.audio_dir / str(video_id),
    ]:
        if dir_path.exists():
            shutil.rmtree(dir_path)

    if video.output_path:
        p = Path(video.output_path)
        if p.exists():
            p.unlink()

    # Delete script (cascades to scenes) and video
    script = video.script
    db.delete(video)
    if script:
        db.delete(script)
    db.commit()

    return {"message": "Video project deleted"}
