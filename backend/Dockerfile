# Use official Python slim image
FROM python:3.13-slim

# Install system dependencies needed for some Python packages
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Install uv (the package manager you've been using)
RUN pip install --no-cache-dir uv

# Set working directory inside the container
WORKDIR /app

# Copy dependency files first (for better Docker layer caching)
COPY pyproject.toml uv.lock ./

# Install Python dependencies into a virtual environment
RUN uv sync --frozen --no-dev

# Copy the rest of the application code
COPY app/ ./app/
COPY data/ ./data/
COPY models/ ./models/

# Expose the port FastAPI will run on
EXPOSE 8000

# Run the server
CMD ["uv", "run", "uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]