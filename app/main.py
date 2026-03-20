from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.database import init_db
from app.api import voice, scripts, images, videos, utils, music

app = FastAPI(
    title="Video Creator API",
    description="""
## Automated YouTube Video Generation Microservice

This API lets you generate YouTube videos automatically from a topic.

### Workflow
1. **Voice Setup** — Upload a 60-sec voice sample (one-time)
2. **Script Phase** — Generate a script from a topic, review/edit, then approve
3. **Image Phase** — Fetch images from Pexels, preview/replace, then approve
4. **Video Generation** — Generate the final MP4, check progress, download

### Supported Languages
- English (`en`)
- Hindi (`hi`)
- Urdu (`ur`)
""",
    version="1.0.0",
    openapi_tags=[
        {
            "name": "Voice",
            "description": "Upload your voice sample for cloning. Only needed once.",
        },
        {
            "name": "Scripts",
            "description": "Generate, view, edit, and approve video scripts.",
        },
        {
            "name": "Images",
            "description": "Fetch, preview, replace, and approve images for each scene.",
        },
        {
            "name": "Videos",
            "description": "Generate, track, download, and manage video projects.",
        },
        {
            "name": "Utilities",
            "description": "List available languages and TTS voices.",
        },
        {
            "name": "Music",
            "description": "Search, preview, and manage background music tracks.",
        },
    ],
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(voice.router, prefix="/api/voice", tags=["Voice"])
app.include_router(scripts.router, prefix="/api/scripts", tags=["Scripts"])
app.include_router(images.router, prefix="/api/videos", tags=["Images"])
app.include_router(videos.router, prefix="/api/videos", tags=["Videos"])
app.include_router(utils.router, prefix="/api", tags=["Utilities"])
app.include_router(music.router, prefix="/api/music", tags=["Music"])


@app.on_event("startup")
def on_startup():
    init_db()


@app.get("/")
def root():
    return {"message": "Video Creator API is running"}
