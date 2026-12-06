# FreightQuote AI - Docker image (one image for FULL / LITE / OFF; entrypoint.sh picks the mode from the hardware)
FROM python:3.11-slim

# Which PyTorch wheels go into the image (set in .env):
#   GPU or unsure : https://download.pytorch.org/whl/cu121
#   CPU-only host : https://download.pytorch.org/whl/cpu   (much smaller image)
ARG TORCH_INDEX_URL=https://download.pytorch.org/whl/cu121

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    TZ=Asia/Kolkata \
    APP_KIND=Freight \
    APP_DATA_DIR=/data \
    HF_HOME=/hf-cache \
    KB_DRIVE_DIR=/kb

WORKDIR /app

# 1) Python packages first, so Docker can reuse this layer when only the code changes
COPY requirements.txt .
RUN pip install torch --index-url "${TORCH_INDEX_URL}" && \
    pip install -r requirements.txt && \
    (pip install llama-cpp-python --extra-index-url https://abetlen.github.io/llama-cpp-python/whl/cpu \
        || echo "llama-cpp-python not installed (LITE on CPU will not be available)") && \
    (pip install prophet || echo "prophet not installed (simple trend model will be used)")

# 2) The application code
COPY app/ /app/
COPY entrypoint.sh /entrypoint.sh

# 3) Non-root user that owns the data folders
RUN sed -i 's/\r$//' /entrypoint.sh && chmod +x /entrypoint.sh && \
    useradd --create-home --uid 1000 appuser && \
    mkdir -p /data /hf-cache /kb && \
    chown -R appuser:appuser /app /data /hf-cache /kb

USER appuser
EXPOSE 8000

ENTRYPOINT ["/entrypoint.sh"]
CMD ["uvicorn", "server:app", "--host", "0.0.0.0", "--port", "8000", "--workers", "1"]
