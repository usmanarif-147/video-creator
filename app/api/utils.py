from fastapi import APIRouter

from app.schemas import LanguageOut, VoiceOption

router = APIRouter()

SUPPORTED_LANGUAGES = [
    LanguageOut(code="en", name="English"),
    LanguageOut(code="hi", name="Hindi"),
    LanguageOut(code="ur", name="Urdu"),
]

# Popular Edge TTS voices for supported languages
EDGE_TTS_VOICES = [
    VoiceOption(name="en-US-GuyNeural", gender="Male", language="en"),
    VoiceOption(name="en-US-JennyNeural", gender="Female", language="en"),
    VoiceOption(name="en-GB-RyanNeural", gender="Male", language="en"),
    VoiceOption(name="hi-IN-MadhurNeural", gender="Male", language="hi"),
    VoiceOption(name="hi-IN-SwaraNeural", gender="Female", language="hi"),
    VoiceOption(name="ur-PK-AsadNeural", gender="Male", language="ur"),
    VoiceOption(name="ur-PK-UzmaNeural", gender="Female", language="ur"),
]


@router.get("/languages", response_model=list[LanguageOut], summary="List languages", description="Returns all supported languages: English (en), Hindi (hi), Urdu (ur).")
async def list_languages():
    """List available languages."""
    return SUPPORTED_LANGUAGES


@router.get("/voices", response_model=list[VoiceOption], summary="List TTS voices", description="Returns available Edge TTS voices. Optionally filter by language code (en, hi, ur).")
async def list_voices(language: str = None):
    """List available Edge TTS voices, optionally filtered by language."""
    if language:
        return [v for v in EDGE_TTS_VOICES if v.language == language]
    return EDGE_TTS_VOICES
