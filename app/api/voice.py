import shutil
from pathlib import Path

from fastapi import APIRouter, UploadFile, File, HTTPException

from app.config import settings
from app.schemas import VoiceStatusOut

router = APIRouter()


@router.post("/upload", summary="Upload voice sample", description="Upload a 60-second audio clip of your voice (WAV, MP3, etc). This is used for voice cloning. Only needs to be done once.")
async def upload_voice_sample(file: UploadFile = File(..., description="Audio file (WAV or MP3, ~60 seconds)")):
    """Upload a 60-second voice sample for cloning."""
    if not file.content_type or not file.content_type.startswith("audio/"):
        raise HTTPException(status_code=400, detail="File must be an audio file")

    settings.voice_samples_dir.mkdir(parents=True, exist_ok=True)

    # Save with original extension
    ext = Path(file.filename).suffix if file.filename else ".wav"
    dest = settings.voice_samples_dir / f"voice_sample{ext}"

    with open(dest, "wb") as f:
        shutil.copyfileobj(file.file, f)

    return {"message": "Voice sample uploaded", "filename": dest.name}


@router.get("/status", response_model=VoiceStatusOut, summary="Check voice status", description="Check whether a voice sample has been uploaded and is ready for cloning.")
async def voice_status():
    """Check if a voice sample has been uploaded."""
    samples = list(settings.voice_samples_dir.glob("voice_sample.*")) if settings.voice_samples_dir.exists() else []
    if samples:
        return VoiceStatusOut(
            has_voice_sample=True,
            voice_ready=True,
            sample_filename=samples[0].name,
        )
    return VoiceStatusOut(has_voice_sample=False, voice_ready=False)
