import json
from datetime import datetime

from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, Float
from sqlalchemy.orm import relationship

from app.database import Base


class Script(Base):
    __tablename__ = "scripts"

    id = Column(Integer, primary_key=True, index=True)
    topic = Column(String(500), nullable=False)
    language = Column(String(10), default="en")
    status = Column(String(20), default="draft")  # draft, approved
    raw_scenes = Column(Text, default="[]")  # JSON string
    created_at = Column(DateTime, default=datetime.utcnow)

    scenes = relationship("Scene", back_populates="script", cascade="all, delete-orphan")
    video = relationship("Video", back_populates="script", uselist=False, cascade="all, delete-orphan")

    @property
    def scenes_data(self) -> list:
        return json.loads(self.raw_scenes) if self.raw_scenes else []

    @scenes_data.setter
    def scenes_data(self, value: list):
        self.raw_scenes = json.dumps(value)


class Scene(Base):
    __tablename__ = "scenes"

    id = Column(Integer, primary_key=True, index=True)
    script_id = Column(Integer, ForeignKey("scripts.id"), nullable=False)
    scene_number = Column(Integer, nullable=False)
    narration = Column(Text, nullable=False)
    keywords = Column(String(500), default="")
    duration = Column(Float, default=5.0)
    visual_style = Column(String(50), default="single_image")
    text_overlay = Column(String(500), default="")
    transition = Column(String(50), default="crossfade")
    image_paths = Column(Text, default="[]")  # JSON string of paths

    script = relationship("Script", back_populates="scenes")

    @property
    def image_list(self) -> list:
        return json.loads(self.image_paths) if self.image_paths else []

    @image_list.setter
    def image_list(self, value: list):
        self.image_paths = json.dumps(value)


class Video(Base):
    __tablename__ = "videos"

    id = Column(Integer, primary_key=True, index=True)
    script_id = Column(Integer, ForeignKey("scripts.id"), nullable=False)
    status = Column(String(30), default="pending")
    # pending, fetching_images, images_ready, generating, completed, failed
    progress = Column(Integer, default=0)  # 0-100
    error_message = Column(Text, nullable=True)
    output_path = Column(String(500), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    script = relationship("Script", back_populates="video")
