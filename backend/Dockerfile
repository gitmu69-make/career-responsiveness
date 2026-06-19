FROM python:3.10-slim

WORKDIR /app

# Install system dependencies (minimal)
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    postgresql-client \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements
COPY requirements.txt .

# Install Python dependencies with pip cache and timeout
RUN pip install --no-cache-dir --default-timeout=1000 --retries 5 -r requirements.txt || pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY app ./app
COPY migrations ./migrations

# Create logs directory
RUN mkdir -p logs

# Expose port
EXPOSE 8000

# Run application (no healthcheck for faster startup)
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
