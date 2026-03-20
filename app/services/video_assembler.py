"""
Video assembler — sends render jobs to the Remotion service.
Handles audio generation, payload construction, and progress tracking.
"""
import asyncio
import logging
import time
from pathlib import Path

import httpx

from app.config import settings

logger = logging.getLogger(__name__)

FPS = settings.video_fps
WIDTH = settings.video_width
HEIGHT = settings.video_height

TRANSITION_TYPES = ["crossfade", "slide_left", "slide_right", "wipe"]


def _build_render_payload(video_id: int, scenes: list[dict], language: str) -> dict:
    """Build the JSON payload for the Remotion render service."""
    remotion_scenes = []
    for i, scene in enumerate(scenes):
        duration_secs = scene["duration"]
        duration_frames = int(duration_secs * FPS)

        # Assign transition (cycle through types, no transition for last scene)
        transition = TRANSITION_TYPES[i % len(TRANSITION_TYPES)] if i < len(scenes) - 1 else "none"

        remotion_scenes.append({
            "sceneNumber": scene["scene_number"],
            "durationInFrames": duration_frames,
            "visualStyle": scene["visual_style"],
            "transition": transition,
            "transitionDurationInFrames": 15,
            "textOverlay": scene.get("text_overlay", ""),
            "textAnimation": "word_by_word" if scene["visual_style"] == "text_with_image" else "typewriter",
            "imagePaths": scene.get("image_paths", []),
            "audioPath": scene.get("audio_path", ""),
            "audioDurationMs": int(duration_secs * 1000),
        })

    # Check for background music
    bg_music_path = settings.audio_dir / str(video_id) / "background_music.mp3"

    return {
        "videoId": video_id,
        "width": WIDTH,
        "height": HEIGHT,
        "fps": FPS,
        "scenes": remotion_scenes,
        "audio": {
            "backgroundMusicPath": str(bg_music_path) if bg_music_path.exists() else None,
            "musicVolume": 0.15,
        },
        "style": {
            "fontFamily": "Liberation Sans",
            "primaryColor": "#FFD700",
            "backgroundColor": "#1a1a2e",
            "accentColor": "#e94560",
        },
        "outputPath": str(settings.videos_dir / f"video_{video_id}.mp4"),
    }


def assemble_video(video_id: int) -> Path:
    """Assemble all scenes into a final video via the Remotion service."""
    from app.database import SessionLocal
    from app.models import Video, Scene

    db = SessionLocal()
    try:
        video = db.query(Video).filter(Video.id == video_id).first()
        if not video:
            raise ValueError(f"Video {video_id} not found")

        script = video.script
        scenes = sorted(script.scenes, key=lambda s: s.scene_number)

        # Generate audio for all scenes
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)

        from app.services.voice_cloner import generate_scene_audio

        scene_data_list = []
        total = len(scenes)

        for i, scene in enumerate(scenes):
            audio_path, duration = loop.run_until_complete(
                generate_scene_audio(
                    video_id=video_id,
                    scene_number=scene.scene_number,
                    narration=scene.narration,
                    language=script.language,
                )
            )

            scene.duration = duration
            db.commit()

            scene_data_list.append({
                "scene_number": scene.scene_number,
                "narration": scene.narration,
                "keywords": scene.keywords,
                "visual_style": scene.visual_style,
                "text_overlay": scene.text_overlay,
                "image_paths": scene.image_list,
                "audio_path": str(audio_path),
                "duration": duration,
            })

            video.progress = int(((i + 1) / total) * 30)  # Audio gen is 0-30%
            db.commit()

        loop.close()

        if not scene_data_list:
            raise ValueError("No scenes to assemble")

        # Prepare background music
        from app.services.music_manager import load_and_prepare_music
        total_duration_ms = int(sum(s["duration"] for s in scene_data_list) * 1000)
        music = load_and_prepare_music(total_duration_ms)
        if music:
            music_path = settings.audio_dir / str(video_id) / "background_music.mp3"
            music_path.parent.mkdir(parents=True, exist_ok=True)
            music.export(str(music_path), format="mp3")

        video.progress = 35
        db.commit()

        # Build payload and send to Remotion
        payload = _build_render_payload(video_id, scene_data_list, script.language)

        remotion_url = settings.remotion_service_url
        with httpx.Client(timeout=30.0) as client:
            # Start render job
            resp = client.post(f"{remotion_url}/render", json=payload)
            resp.raise_for_status()
            job_id = resp.json()["jobId"]

            logger.info(f"Remotion render job started: {job_id} for video {video_id}")

            # Poll for progress
            while True:
                time.sleep(2)
                status_resp = client.get(f"{remotion_url}/render/{job_id}/status")
                status_resp.raise_for_status()
                status_data = status_resp.json()

                render_status = status_data["status"]
                render_progress = status_data.get("progress", 0)

                # Map Remotion progress (0-100) to our progress (35-95)
                video.progress = 35 + int(render_progress * 0.6)
                db.commit()

                if render_status == "completed":
                    break
                elif render_status == "failed":
                    raise RuntimeError(f"Remotion render failed: {status_data.get('error', 'Unknown error')}")

        output_path = Path(payload["outputPath"])

        video.status = "completed"
        video.progress = 100
        video.output_path = str(output_path)
        db.commit()

        return output_path

    except Exception as e:
        logger.error(f"Video assembly failed for video {video_id}: {e}")
        video = db.query(Video).filter(Video.id == video_id).first()
        if video:
            video.status = "failed"
            video.error_message = str(e)
            db.commit()
        raise
    finally:
        db.close()


def assemble_video_job(video_id: int):
    """Entry point for the RQ worker job."""
    assemble_video(video_id)
