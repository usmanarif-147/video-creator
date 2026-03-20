"""
Voice cloning service — generates TTS audio using Edge TTS,
then clones the user's voice using OpenVoice v2.
Falls back to Edge TTS if cloning fails.
"""

import asyncio
import logging
from pathlib import Path

import edge_tts
from pydub import AudioSegment

from app.config import settings

logger = logging.getLogger(__name__)

# Default voices per language
DEFAULT_VOICES = {
    "en": "en-US-GuyNeural",
    "hi": "hi-IN-MadhurNeural",
    "ur": "ur-PK-AsadNeural",
}


async def _generate_edge_tts(text: str, language: str, output_path: Path) -> Path:
    """Generate TTS audio using Edge TTS."""
    voice = DEFAULT_VOICES.get(language, DEFAULT_VOICES["en"])
    communicate = edge_tts.Communicate(text, voice)
    await communicate.save(str(output_path))
    return output_path


def _clone_voice(base_audio_path: Path, reference_path: Path, output_path: Path) -> Path:
    """Clone voice using OpenVoice v2."""
    try:
        from openvoice import se_extractor
        from openvoice.api import ToneColorConverter

        ckpt_path = Path("checkpoints/converter")
        if not ckpt_path.exists():
            logger.warning("OpenVoice checkpoints not found, skipping cloning")
            return base_audio_path

        tone_color_converter = ToneColorConverter(str(ckpt_path / "config.json"))
        tone_color_converter.load_ckpt(str(ckpt_path / "checkpoint.pth"))

        # Extract tone color from reference
        target_se, _ = se_extractor.get_se(
            str(reference_path), tone_color_converter, vad=True
        )

        # Extract tone color from base audio
        source_se, _ = se_extractor.get_se(
            str(base_audio_path), tone_color_converter, vad=True
        )

        # Convert
        tone_color_converter.convert(
            audio_src_path=str(base_audio_path),
            src_se=source_se,
            tgt_se=target_se,
            output_path=str(output_path),
        )

        return output_path

    except Exception as e:
        logger.error(f"Voice cloning failed: {e}. Using base TTS audio.")
        return base_audio_path


def get_audio_duration(audio_path: Path) -> float:
    """Get duration of an audio file in seconds."""
    audio = AudioSegment.from_file(str(audio_path))
    return audio.duration_seconds


async def generate_scene_audio(
    video_id: int,
    scene_number: int,
    narration: str,
    language: str = "en",
) -> tuple[Path, float]:
    """
    Generate audio for a single scene.
    Returns (audio_path, duration_seconds).
    """
    audio_dir = settings.audio_dir / str(video_id)
    audio_dir.mkdir(parents=True, exist_ok=True)

    base_path = audio_dir / f"scene_{scene_number}_base.mp3"
    final_path = audio_dir / f"scene_{scene_number}.mp3"

    # Step 1: Generate base TTS
    await _generate_edge_tts(narration, language, base_path)

    # Step 2: Try voice cloning
    voice_samples = list(settings.voice_samples_dir.glob("voice_sample.*")) if settings.voice_samples_dir.exists() else []

    if voice_samples:
        result_path = _clone_voice(base_path, voice_samples[0], final_path)
        if result_path != final_path:
            # Cloning failed, copy base to final
            import shutil
            shutil.copy2(base_path, final_path)
    else:
        import shutil
        shutil.copy2(base_path, final_path)

    duration = get_audio_duration(final_path)
    return final_path, duration


async def generate_all_scene_audio(
    video_id: int,
    scenes: list[dict],
    language: str = "en",
) -> list[tuple[Path, float]]:
    """Generate audio for all scenes. Returns list of (path, duration) tuples."""
    results = []
    for scene in scenes:
        path, duration = await generate_scene_audio(
            video_id=video_id,
            scene_number=scene["scene_number"],
            narration=scene["narration"],
            language=language,
        )
        results.append((path, duration))
    return results
