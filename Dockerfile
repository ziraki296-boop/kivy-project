# Base image Ubuntu 22.04
FROM ubuntu:22.04

ENV DEBIAN_FRONTEND=noninteractive

# Install system dependencies
RUN apt update && apt install -y --no-install-recommends \
    python3 python3-pip python3-setuptools python3-venv \
    openjdk-17-jdk git zip unzip curl wget build-essential pkg-config \
    autoconf automake libtool \
    libffi-dev libssl-dev libsqlite3-dev \
    zlib1g-dev libncurses5-dev libgdbm-dev libnss3-dev libreadline-dev \
    libjpeg-dev libfreetype6-dev libgl1-mesa-glx libmtdev1 \
    libx11-dev libxcursor1 libxrandr2 libxi6 libxinerama1 libxcomposite1 \
    xvfb \
    && rm -rf /var/lib/apt/lists/*

# Upgrade pip & install Buildozer + Cython
RUN python3 -m pip install --upgrade pip setuptools wheel cython
RUN python3 -m pip install buildozer

# Buat user non-root
RUN useradd -m appuser
USER appuser
WORKDIR /app

# Copy project ke container, pastikan ownership benar
COPY --chown=appuser:appuser . /app

# Default perintah build APK debug
CMD ["buildozer", "-v", "android", "debug"]
