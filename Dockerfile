# Voice Extractor Docker Image
# This Dockerfile creates a containerized environment for running the Voice Extractor tool

# Use Python 3.7 slim image for compatibility with Spleeter
FROM python:3.7-slim

# Set environment variables
ENV PYTHONUNBUFFERED=1
ENV PYTHONDONTWRITEBYTECODE=1
ENV DEBIAN_FRONTEND=noninteractive

# Set working directory
WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    ffmpeg \
    libsndfile1 \
    libasound2-dev \
    portaudio19-dev \
    python3-dev \
    gcc \
    g++ \
    make \
    wget \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements first for better caching
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Create necessary directories
RUN mkdir -p /app/chunks /app/spleeter_chunks /app/output

# Set permissions
RUN chmod +x voiceextract.py

# Create a non-root user for security
RUN useradd --create-home --shell /bin/bash voiceextract && \
    chown -R voiceextract:voiceextract /app

# Switch to non-root user
USER voiceextract

# Set volume mount points
VOLUME ["/app/input", "/app/output"]

# Set default working directory
WORKDIR /app

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD python -c "import spleeter; print('Spleeter available')" || exit 1

# Default command
ENTRYPOINT ["python", "voiceextract.py"]

# Example usage:
# docker run -v /path/to/input:/app/input -v /path/to/output:/app/output \
#   voice-extractor input.wav --input-type audio --output-dir /app/output
