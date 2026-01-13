import os, uuid, json
from pathlib import Path
from .celery_app import celery_app
from .services.media import ensure_dir, extract_audio_ffmpeg, chunk_audio_ffmpeg
from .services.transcribe import transcribe
from .services.summarize import summarize, topicwise_summary
from .services.keywords import extract_keywords

@celery_app.task(bind=True)
def process_video(self, video_path: str, result_dir: str, chunk_seconds: int = 60):
    """Main pipeline: extract audio -> chunk -> transcribe -> summarize -> keywords -> save."""
    ensure_dir(result_dir)
    job_id = Path(video_path).stem + "_" + uuid.uuid4().hex[:8]

    audio_path = os.path.join(result_dir, f"{job_id}.wav")
    chunks_dir = os.path.join(result_dir, f"{job_id}_chunks")

    self.update_state(state="STARTED", meta={"stage":"extract_audio"})
    extract_audio_ffmpeg(video_path, audio_path)

    self.update_state(state="PROGRESS", meta={"stage":"chunk_audio"})
    chunks = chunk_audio_ffmpeg(audio_path, chunk_seconds=chunk_seconds, out_dir=chunks_dir)

    self.update_state(state="PROGRESS", meta={"stage":"transcribe"})
    transcript_segments = transcribe(chunks)
    full_text = " ".join(s["text"] for s in transcript_segments)

    self.update_state(state="PROGRESS", meta={"stage":"summarize"})
    overall_summary = summarize(full_text)
    topic_summaries = topicwise_summary(transcript_segments)

    self.update_state(state="PROGRESS", meta={"stage":"keywords"})
    keywords = extract_keywords(full_text)

    payload = {
        "job_id": job_id,
        "video_path": video_path,
        "transcript_segments": transcript_segments,
        "overall_summary": overall_summary,
        "topic_summaries": topic_summaries,
        "keywords": keywords
    }

    out_json = os.path.join(result_dir, f"{job_id}.json")
    with open(out_json, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2)

    return {"job_id": job_id, "result_file": out_json}
