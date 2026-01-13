import os
from typing import List, Dict

def transcribe_stub(chunks: List[Dict]) -> List[Dict]:
    """Returns fake transcript segments for demo."""
    out = []
    for i, c in enumerate(chunks):
        out.append({
            "start": c["start"],
            "end": c["end"],
            "text": f"[stub transcript] This is chunk {i}. Replace TRANSCRIBE_MODE with gcp for real transcription."
        })
    return out

def transcribe_gcp(chunks: List[Dict]) -> List[Dict]:
    """Google Cloud Speech-to-Text v1 sample (sync) for short chunks.
    NOTE: For production, use async long_running_recognize and GCS.
    """
    from google.cloud import speech_v1p1beta1 as speech

    client = speech.SpeechClient()
    config = speech.RecognitionConfig(
        encoding=speech.RecognitionConfig.AudioEncoding.LINEAR16,
        sample_rate_hertz=16000,
        language_code="en-US",
        enable_automatic_punctuation=True,
    )

    segments = []
    for c in chunks:
        with open(c["path"], "rb") as f:
            audio = speech.RecognitionAudio(content=f.read())
        resp = client.recognize(config=config, audio=audio)
        text = " ".join([r.alternatives[0].transcript for r in resp.results]) if resp.results else ""
        segments.append({"start": c["start"], "end": c["end"], "text": text})
    return segments

def transcribe(chunks: List[Dict]) -> List[Dict]:
    mode = os.getenv("TRANSCRIBE_MODE", "stub").lower()
    if mode == "gcp":
        return transcribe_gcp(chunks)
    return transcribe_stub(chunks)
