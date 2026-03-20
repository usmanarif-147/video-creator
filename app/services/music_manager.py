"""
Music manager — handles background music: loading, looping, volume control, fading.
"""

import logging
from pathlib import Path

from pydub import AudioSegment

from app.config import settings

logger = logging.getLogger(__name__)


def get_available_tracks() -> list[Path]:
    """List available background music tracks."""
    if not settings.music_dir.exists():
        return []
    return sorted(settings.music_dir.glob("*.mp3")) + sorted(settings.music_dir.glob("*.wav"))


def load_and_prepare_music(target_duration_ms: int, volume_reduction_db: float = -15) -> AudioSegment | None:
    """
    Load a background music track, loop it to match target duration,
    reduce volume, and add fade in/out.

    Returns None if no music tracks available.
    """
    tracks = get_available_tracks()
    if not tracks:
        logger.info("No background music tracks found in storage/music/")
        return None

    # Use the first available track
    track = AudioSegment.from_file(str(tracks[0]))

    # Loop to fill the target duration
    if len(track) < target_duration_ms:
        loops_needed = (target_duration_ms // len(track)) + 1
        track = track * loops_needed

    # Trim to exact duration
    track = track[:target_duration_ms]

    # Reduce volume
    track = track + volume_reduction_db

    # Fade in (2 sec) and fade out (3 sec)
    track = track.fade_in(2000).fade_out(3000)

    return track


async def ensure_background_music(topic: str, video_id: int, target_duration_ms: int) -> AudioSegment | None:
    """
    Ensure background music is available. First checks local tracks,
    then falls back to Pixabay if no local tracks exist.

    Returns prepared music AudioSegment or None.
    """
    tracks = get_available_tracks()

    if not tracks:
        # Try Pixabay
        try:
            from app.services.pixabay_client import search_and_download_background_music
            duration_secs = target_duration_ms // 1000
            downloaded = await search_and_download_background_music(topic, video_id, duration_secs)
            if downloaded:
                logger.info(f"Downloaded background music from Pixabay: {downloaded}")
        except Exception as e:
            logger.error(f"Failed to get music from Pixabay: {e}")

    # Now try to load and prepare (will pick up any newly downloaded tracks too)
    return load_and_prepare_music(target_duration_ms)


def mix_audio_with_music(narration_path: Path, music: AudioSegment, output_path: Path) -> Path:
    """Mix narration audio with background music."""
    narration = AudioSegment.from_file(str(narration_path))

    # Ensure music matches narration length
    if len(music) > len(narration):
        music = music[:len(narration)]
    elif len(music) < len(narration):
        silence = AudioSegment.silent(duration=len(narration) - len(music))
        music = music + silence

    # Overlay
    mixed = narration.overlay(music)
    mixed.export(str(output_path), format="mp3")
    return output_path
