import os, subprocess, math, json
from pathlib import Path

def ensure_dir(p: str):
    Path(p).mkdir(parents=True, exist_ok=True)

def extract_audio_ffmpeg(video_path: str, out_wav_path: str, sample_rate: int = 16000):
    """Extract mono WAV audio suitable for speech-to-text."""
    cmd = [
        "ffmpeg", "-y",
        "-i", video_path,
        "-ac", "1",
        "-ar", str(sample_rate),
        "-vn",
        out_wav_path
    ]
    subprocess.run(cmd, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)

def get_media_duration_seconds(path: str) -> float:
    """Uses ffprobe to get duration."""
    cmd = [
        "ffprobe", "-v", "error",
        "-show_entries", "format=duration",
        "-of", "json",
        path
    ]
    p = subprocess.run(cmd, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    data = json.loads(p.stdout.decode("utf-8"))
    return float(data["format"]["duration"])

def chunk_audio_ffmpeg(wav_path: str, chunk_seconds: int, out_dir: str):
    """Split WAV into chunks; returns list of chunk file paths with start/end seconds."""
    ensure_dir(out_dir)
    duration = get_media_duration_seconds(wav_path)
    chunks = []
    n = math.ceil(duration / chunk_seconds)
    for i in range(n):
        start = i * chunk_seconds
        end = min((i+1) * chunk_seconds, duration)
        out = os.path.join(out_dir, f"chunk_{i:04d}.wav")
        cmd = [
            "ffmpeg", "-y",
            "-ss", str(start),
            "-t", str(end - start),
            "-i", wav_path,
            "-ac", "1", "-ar", "16000",
            out
        ]
        subprocess.run(cmd, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        chunks.append({"path": out, "start": start, "end": end})
    return chunks
