from pydantic import BaseModel
import os

class Settings(BaseModel):
    SECRET_KEY: str = os.getenv("SECRET_KEY", "dev")
    UPLOAD_DIR: str = os.getenv("UPLOAD_DIR", "/app/uploads")
    RESULT_DIR: str = os.getenv("RESULT_DIR", "/app/results")

    REDIS_URL: str = os.getenv("REDIS_URL", "redis://redis:6379/0")
    CELERY_BROKER_URL: str = os.getenv("CELERY_BROKER_URL", "redis://redis:6379/0")
    CELERY_RESULT_BACKEND: str = os.getenv("CELERY_RESULT_BACKEND", "redis://redis:6379/0")

    TRANSCRIBE_MODE: str = os.getenv("TRANSCRIBE_MODE", "stub")   # stub|gcp
    SUMMARIZE_MODE: str = os.getenv("SUMMARIZE_MODE", "stub")     # stub|hf
    KEYWORDS_MODE: str = os.getenv("KEYWORDS_MODE", "stub")       # stub|keybert

    HF_SUMMARY_MODEL: str = os.getenv("HF_SUMMARY_MODEL", "sshleifer/distilbart-cnn-12-6")

    GOOGLE_APPLICATION_CREDENTIALS: str = os.getenv("GOOGLE_APPLICATION_CREDENTIALS", "")
