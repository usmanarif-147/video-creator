from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Video, Scene
from app.schemas import SceneOut, ImageReplaceRequest
from app.services.image_fetcher import fetch_images_for_scenes

router = APIRouter()


@router.post("/{video_id}/fetch-images", summary="Fetch images from Pexels", description="Search and download landscape images from Pexels for each scene using the scene's keywords. Script must be approved first. Requires PEXELS_API_KEY in .env.")
async def fetch_images(video_id: int, db: Session = Depends(get_db)):
    """Fetch images from Pexels for all scenes."""
    video = db.query(Video).filter(Video.id == video_id).first()
    if not video:
        raise HTTPException(status_code=404, detail="Video not found")

    script = video.script
    if not script or script.status != "approved":
        raise HTTPException(status_code=400, detail="Script must be approved first")

    video.status = "fetching_images"
    db.commit()

    scenes = sorted(script.scenes, key=lambda s: s.scene_number)
    try:
        await fetch_images_for_scenes(video.id, scenes)
        video.status = "images_ready"
    except Exception as e:
        video.status = "failed"
        video.error_message = str(e)

    db.commit()
    db.refresh(video)
    return {"status": video.status, "video_id": video.id}


@router.get("/{video_id}/images", summary="Preview scene images", description="View all scenes with their fetched image paths. Use this to review images before approving.")
async def preview_images(video_id: int, db: Session = Depends(get_db)):
    """Preview fetched images for each scene."""
    video = db.query(Video).filter(Video.id == video_id).first()
    if not video:
        raise HTTPException(status_code=404, detail="Video not found")

    scenes = sorted(video.script.scenes, key=lambda s: s.scene_number)
    return [SceneOut.from_orm_model(s) for s in scenes]


@router.put("/{video_id}/images/{scene_id}", summary="Replace scene image", description="Replace the image for a specific scene. Either upload a file or provide an image URL.")
async def replace_image(
    video_id: int,
    scene_id: int,
    file: UploadFile = File(None),
    body: ImageReplaceRequest = None,
    db: Session = Depends(get_db),
):
    """Replace an image for a specific scene — upload a file or provide a URL."""
    video = db.query(Video).filter(Video.id == video_id).first()
    if not video:
        raise HTTPException(status_code=404, detail="Video not found")

    scene = db.query(Scene).filter(Scene.id == scene_id, Scene.script_id == video.script_id).first()
    if not scene:
        raise HTTPException(status_code=404, detail="Scene not found")

    from app.config import settings
    import shutil
    import httpx
    from pathlib import Path

    scene_dir = settings.images_dir / str(video.id) / str(scene.scene_number)
    scene_dir.mkdir(parents=True, exist_ok=True)

    if file:
        dest = scene_dir / f"replaced_{file.filename}"
        with open(dest, "wb") as f:
            shutil.copyfileobj(file.file, f)
        scene.image_list = [str(dest)]
    elif body and body.image_url:
        async with httpx.AsyncClient() as client:
            resp = await client.get(body.image_url)
            resp.raise_for_status()
        dest = scene_dir / "replaced_image.jpg"
        dest.write_bytes(resp.content)
        scene.image_list = [str(dest)]
    else:
        raise HTTPException(status_code=400, detail="Provide a file upload or image_url")

    db.commit()
    return {"message": "Image replaced", "scene_id": scene.id}


@router.post("/{video_id}/approve-images", summary="Approve images", description="Approve all scene images. After approval you can proceed to generate the video.")
async def approve_images(video_id: int, db: Session = Depends(get_db)):
    """Approve images to proceed to video generation."""
    video = db.query(Video).filter(Video.id == video_id).first()
    if not video:
        raise HTTPException(status_code=404, detail="Video not found")

    if video.status not in ("images_ready", "fetching_images"):
        raise HTTPException(status_code=400, detail="Images must be fetched first")

    video.status = "images_ready"
    db.commit()
    return {"message": "Images approved", "video_id": video.id}
