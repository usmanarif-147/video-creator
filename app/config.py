from pydantic_settings import BaseSettings
from pathlib import Path


class Settings(BaseSettings):
    # Pexels
    pexels_api_key: str = ""

    # Pixabay
    pixabay_api_key: str = ""

    # Remotion
    remotion_service_url: str = "http://remotion:3100"

    # Redis
    redis_url: str = "redis://localhost:6379/0"

    # Storage
    storage_path: Path = Path("/app/storage")

    # Server
    host: str = "0.0.0.0"
    port: int = 8000

    # Video defaults
    video_width: int = 1920
    video_height: int = 1080
    video_fps: int = 30
    transition_duration: float = 0.5
    music_volume: float = 0.18  # 18% volume for background music

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"

    @property
    def voice_samples_dir(self) -> Path:
        return self.storage_path / "voice_samples"

    @property
    def audio_dir(self) -> Path:
        return self.storage_path / "audio"

    @property
    def images_dir(self) -> Path:
        return self.storage_path / "images"

    @property
    def music_dir(self) -> Path:
        return self.storage_path / "music"

    @property
    def videos_dir(self) -> Path:
        return self.storage_path / "videos"

    @property
    def sfx_dir(self) -> Path:
        return self.storage_path / "sfx"

    @property
    def db_path(self) -> Path:
        return self.storage_path / "db" / "video_creator.db"


settings = Settings()
