# Multi-stage Dockerfile for OSINT Visual SAT
# Supports multiple architectures and cloud providers

ARG PYTHON_VERSION=3.11
ARG CUDA_VERSION=11.8

# Base stage - common for all platforms
FROM python:${PYTHON_VERSION}-slim as base

# Set environment variables
ENV PYTHONUNBUFFERED=1
ENV PYTHONDONTWRITEBYTECODE=1
ENV DEBIAN_FRONTEND=noninteractive

# Install system dependencies
RUN apt-get update && apt-get install -y \
    build-essential \
    curl \
    git \
    libopencv-dev \
    libglib2.0-0 \
    libsm6 \
    libxext6 \
    libxrender-dev \
    libgomp1 \
    ffmpeg \
    && rm -rf /var/lib/apt/lists/*

# Create app directory
WORKDIR /app

# Copy requirements and install Python dependencies
COPY requirements.txt setup.py ./
RUN python setup.py

# Development stage
FROM base as development
COPY . .
EXPOSE 8000
CMD ["python", "osint.py", "--server"]

# Production stage
FROM base as production

# Copy application code
COPY config.py core.py temporal.py osint.py ./
COPY config.json ./
COPY cloud/ ./cloud/

# Create non-root user
RUN useradd --create-home --shell /bin/bash osint
RUN chown -R osint:osint /app
USER osint

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=60s --retries=3 \
    CMD python -c "from osint import OSINTAgent; agent = OSINTAgent(); print('healthy' if agent.get_status()['initialized'] else exit(1))"

EXPOSE 8000
CMD ["python", "osint.py", "--server", "--host", "0.0.0.0", "--port", "8000"]

# GPU stage (NVIDIA)
FROM nvidia/cuda:${CUDA_VERSION}-runtime-ubuntu20.04 as gpu

ENV PYTHONUNBUFFERED=1
ENV PYTHONDONTWRITEBYTECODE=1
ENV DEBIAN_FRONTEND=noninteractive

# Install Python and system dependencies
RUN apt-get update && apt-get install -y \
    python3.11 \
    python3.11-pip \
    python3.11-dev \
    build-essential \
    curl \
    git \
    libopencv-dev \
    libglib2.0-0 \
    libsm6 \
    libxext6 \
    libxrender-dev \
    libgomp1 \
    ffmpeg \
    && rm -rf /var/lib/apt/lists/*

# Create symlinks
RUN ln -s /usr/bin/python3.11 /usr/bin/python
RUN ln -s /usr/bin/pip3 /usr/bin/pip

WORKDIR /app

# Install GPU-specific requirements
COPY requirements.txt setup.py ./
RUN python setup.py

# Copy application
COPY . .

# Create non-root user
RUN useradd --create-home --shell /bin/bash osint
RUN chown -R osint:osint /app
USER osint

EXPOSE 8000
CMD ["python", "osint.py", "--server", "--gpu"]

# ARM/Mobile stage
FROM python:${PYTHON_VERSION}-slim as arm

ENV PYTHONUNBUFFERED=1
ENV PYTHONDONTWRITEBYTECODE=1
ENV DEBIAN_FRONTEND=noninteractive

# Install ARM-specific dependencies
RUN apt-get update && apt-get install -y \
    build-essential \
    curl \
    git \
    libopencv-dev \
    libatlas-base-dev \
    liblapack-dev \
    libblas-dev \
    libhdf5-dev \
    pkg-config \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Copy and install with ARM optimizations
COPY requirements.txt setup.py ./
ENV TERMUX_VERSION=1
RUN python setup.py

COPY . .

# Optimize for ARM
RUN python -c "import torch; torch.set_num_threads(2)"

EXPOSE 8000
CMD ["python", "osint.py", "--server", "--mobile"]
