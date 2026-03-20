FROM python:3.11-slim

# Install system dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    ffmpeg \
    libsndfile1 \
    git \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Install OpenVoice (voice cloning) — separate step due to git dependency
RUN pip install --no-cache-dir git+https://github.com/myshell-ai/OpenVoice.git || \
    echo "WARNING: OpenVoice install failed, voice cloning will use Edge TTS fallback"

# Copy application code
COPY . .

# Create storage directories
RUN mkdir -p storage/voice_samples storage/audio storage/images \
    storage/music storage/videos storage/db

EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
