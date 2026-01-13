# AI-Powered Lecture Video Summarizer

An end-to-end AI application that automatically generates concise, structured summaries from long academic lecture videos.
The system extracts audio from uploaded videos, converts speech to text, applies transformer-based NLP models for summarization,
and presents the results through a modern web interface.

This project combines AI/NLP techniques with scalable backend engineering, asynchronous processing,
and containerized deployment.


## Features

- Upload lecture videos (MP4, MKV, etc.)
- Automatic audio extraction using FFmpeg
- Audio chunking to handle long recordings efficiently
- Speech-to-text transcription (pluggable implementation)
- Transformer-based abstractive summarization
- Keyword extraction for topic identification
- Topic-wise summaries with timestamps
- Asynchronous background processing with Celery and Redis
- Responsive React-based frontend
- Fully containerized using Docker and Docker Compose


## AI Models & Techniques Used

### Speech-to-Text
- Stub mode (default) – placeholder transcription for fast local runs
- Google Cloud Speech-to-Text (optional) – accurate cloud-based transcription

### Text Summarization
- HuggingFace Transformer models:
  - facebook/bart-large-cnn
  - sshleifer/distilbart-cnn-12-6
  - t5-small

### Keyword Extraction
- KeyBERT (BERT-based embeddings)


## System Architecture

1. User uploads a lecture video via the React UI
2. Backend extracts audio using FFmpeg
3. Audio is split into fixed-length chunks
4. Each chunk is transcribed into text
5. Transcripts are summarized using transformer models
6. Keywords and topic-wise summaries are generated
7. Processing runs asynchronously using Celery workers
8. Results are returned to the UI with timestamps


## Tech Stack

### Frontend
- React (Vite)
- TypeScript
- Fetch API

### Backend
- Python
- Flask
- Celery
- Redis

### Multimedia
- FFmpeg / FFprobe

### Deployment
- Docker
- Docker Compose

---

## Project Structure

.
├── backend/
│   ├── app/
│   ├── Dockerfile
│   ├── worker.Dockerfile
│   ├── requirements.txt
│   └── .env.example
├── frontend/
│   ├── src/
│   └── Dockerfile
├── docker-compose.yml
└── README.md


## Running the Project Locally

### Prerequisites
- Docker
- Docker Compose

### Start the application

docker compose up --build

### Access
- Web UI: http://localhost:5173
- Backend health: http://localhost:5000/api/health


## Environment Configuration

File: backend/.env.example

FLASK_ENV=development
SECRET_KEY=dev
UPLOAD_DIR=/app/uploads
RESULT_DIR=/app/results
REDIS_URL=redis://redis:6379/0
CELERY_BROKER_URL=redis://redis:6379/0
CELERY_RESULT_BACKEND=redis://redis:6379/0

TRANSCRIBE_MODE=stub
SUMMARIZE_MODE=stub
HF_SUMMARY_MODEL=facebook/bart-large-cnn
KEYWORDS_MODE=stub


## Enabling Real AI Models (Optional)

### Transformer Summarization

SUMMARIZE_MODE=hf
HF_SUMMARY_MODEL=facebook/bart-large-cnn

### Keyword Extraction

KEYWORDS_MODE=keybert

### Google Speech-to-Text

TRANSCRIBE_MODE=gcp
GOOGLE_APPLICATION_CREDENTIALS=/app/keys/gcp-sa.json

Place the service account JSON at:

backend/keys/gcp-sa.json

Do not commit this file to version control.


## Notes & Future Improvements

- Support async transcription for long videos
- Persist results in a database
- Add semantic search using vector databases
- Kubernetes deployment support


## Motivation

This project demonstrates how AI-driven speech recognition and transformer-based summarization
can significantly reduce the time required to review long academic lectures,
while maintaining a scalable and production-ready architecture.
