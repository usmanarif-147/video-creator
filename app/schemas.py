from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


# --- Script ---

class ScriptGenerateRequest(BaseModel):
    topic: str = Field(..., description="Video topic or title", json_schema_extra={"examples": ["Personal Finance Tips"]})
    language: str = Field("en", description="Language code: en, hi, or ur")
    num_scenes: int = Field(5, description="Number of scenes to generate (2-10)", ge=2, le=10)

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "topic": "Personal Finance Tips",
                    "language": "en",
                    "num_scenes": 5,
                },
                {
                    "topic": "بجٹ بنانے کے طریقے",
                    "language": "ur",
                    "num_scenes": 3,
                },
            ]
        }
    }


class SceneOut(BaseModel):
    id: int = Field(..., description="Scene ID")
    scene_number: int = Field(..., description="Order of the scene in the script")
    narration: str = Field(..., description="Text that will be spoken as voiceover")
    keywords: str = Field(..., description="Search keywords for fetching images")
    duration: float = Field(..., description="Scene duration in seconds")
    visual_style: str = Field(
        ...,
        description="Visual style: single_image, single_image_kenburns, single_image_pan, multi_image, text_with_image, quote_frame",
    )
    text_overlay: str = Field("", description="Text shown on screen (for text_with_image or quote_frame styles)")
    transition: str = Field("crossfade", description="Transition type: crossfade, slide_left, slide_right, wipe")
    image_paths: list[str] = Field([], description="Paths to fetched images for this scene")

    class Config:
        from_attributes = True

    @classmethod
    def from_orm_model(cls, scene):
        return cls(
            id=scene.id,
            scene_number=scene.scene_number,
            narration=scene.narration,
            keywords=scene.keywords,
            duration=scene.duration,
            visual_style=scene.visual_style,
            text_overlay=scene.text_overlay,
            transition=scene.transition,
            image_paths=scene.image_list,
        )


class ScriptOut(BaseModel):
    id: int = Field(..., description="Script ID")
    topic: str = Field(..., description="Video topic")
    language: str = Field(..., description="Language code")
    status: str = Field(..., description="Script status: draft or approved")
    scenes: list[SceneOut] = Field([], description="List of scenes in the script")
    created_at: datetime

    class Config:
        from_attributes = True


class ScriptUpdateRequest(BaseModel):
    topic: Optional[str] = Field(None, description="New topic (optional)")
    language: Optional[str] = Field(None, description="New language code (optional)")
    scenes: Optional[list[dict]] = Field(
        None,
        description="Replace all scenes. Each dict: {narration, keywords, duration, visual_style, text_overlay}",
    )

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "topic": "Updated Topic",
                    "scenes": [
                        {
                            "narration": "Welcome to the updated video.",
                            "keywords": "finance money",
                            "duration": 6.0,
                            "visual_style": "text_with_image",
                            "text_overlay": "Updated Topic",
                        },
                        {
                            "narration": "Here is the main content.",
                            "keywords": "saving tips",
                            "duration": 7.0,
                            "visual_style": "single_image_kenburns",
                            "text_overlay": "",
                        },
                    ],
                }
            ]
        }
    }


# --- Video ---

class VideoOut(BaseModel):
    id: int = Field(..., description="Video project ID")
    script_id: int = Field(..., description="Associated script ID")
    status: str = Field(
        ...,
        description="Video status: pending, fetching_images, images_ready, generating, completed, or failed",
    )
    progress: int = Field(..., description="Generation progress 0-100%")
    error_message: Optional[str] = Field(None, description="Error details if status is 'failed'")
    output_path: Optional[str] = Field(None, description="Path to the final .mp4 file")
    created_at: datetime

    class Config:
        from_attributes = True


class ImageReplaceRequest(BaseModel):
    image_url: Optional[str] = Field(None, description="URL of the replacement image to download")

    model_config = {
        "json_schema_extra": {
            "examples": [
                {"image_url": "https://images.pexels.com/photos/3943716/pexels-photo-3943716.jpeg"}
            ]
        }
    }


# --- Voice ---

class VoiceStatusOut(BaseModel):
    has_voice_sample: bool = Field(..., description="Whether a voice sample has been uploaded")
    voice_ready: bool = Field(..., description="Whether the voice is ready for cloning")
    sample_filename: Optional[str] = Field(None, description="Filename of the uploaded sample")


# --- Utility ---

class LanguageOut(BaseModel):
    code: str = Field(..., description="Language code (en, hi, ur)")
    name: str = Field(..., description="Language name")


class VoiceOption(BaseModel):
    name: str = Field(..., description="Edge TTS voice identifier")
    gender: str = Field(..., description="Male or Female")
    language: str = Field(..., description="Language code")
