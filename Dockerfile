FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    HOME=/home/app \
    HF_HOME=/home/app/.cache/huggingface \
    SENTENCE_TRANSFORMERS_HOME=/home/app/.cache/huggingface \
    CHROMA_PATH=/app/.chroma

WORKDIR /app

RUN groupadd --system app \
    && useradd --system --gid app --home-dir /home/app app \
    && mkdir -p /home/app/.cache/huggingface /app/.chroma \
    && chown -R app:app /home/app /app/.chroma

COPY requirements.txt ./requirements.txt
RUN python -m pip install -r requirements.txt

COPY app ./app

USER app
EXPOSE 8000
VOLUME ["/app/.chroma"]

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
