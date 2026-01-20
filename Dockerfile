FROM python:3.11-slim

LABEL maintainer="sparsh-karna"
LABEL description="IndiaAQI-Forecast - Air Quality Prediction System"

# Set working directory
WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    g++ \
    make \
    git \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements first for better caching
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY scripts/ ./scripts/
COPY .env.example .env

# Create necessary directories
RUN mkdir -p data GOV_DATA plots

# Set environment variables
ENV PYTHONUNBUFFERED=1
ENV PYTHONDONTWRITEBYTECODE=1

# Default command
CMD ["python", "scripts/eda/eda_analysis.py"]
