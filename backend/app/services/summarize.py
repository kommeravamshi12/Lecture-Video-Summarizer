import os
from typing import List, Dict

def summarize_stub(full_text: str) -> str:
    return (
        "[stub summary] This is a placeholder summary. Set SUMMARIZE_MODE=hf to enable a HuggingFace model.\n\n"
        "Key ideas: transcription -> chunking -> summarization.\n"
    )

def summarize_hf(full_text: str) -> str:
    from transformers import pipeline
    model_name = os.getenv("HF_SUMMARY_MODEL", "sshleifer/distilbart-cnn-12-6")
    summarizer = pipeline("summarization", model=model_name)
    # Chunk long text for the model
    max_chars = 3500
    parts = [full_text[i:i+max_chars] for i in range(0, len(full_text), max_chars)]
    summaries = []
    for p in parts:
        if not p.strip():
            continue
        s = summarizer(p, max_length=180, min_length=50, do_sample=False)[0]["summary_text"]
        summaries.append(s)
    return "\n\n".join(summaries)

def summarize(full_text: str) -> str:
    mode = os.getenv("SUMMARIZE_MODE", "stub").lower()
    if mode == "hf":
        return summarize_hf(full_text)
    return summarize_stub(full_text)

def topicwise_summary(transcript_segments: List[Dict], window_segments: int = 6) -> List[Dict]:
    """Lightweight topic-wise summaries by grouping adjacent segments."""
    blocks = []
    for i in range(0, len(transcript_segments), window_segments):
        segs = transcript_segments[i:i+window_segments]
        text = " ".join(s["text"] for s in segs)
        if not text.strip():
            continue
        blocks.append({
            "start": segs[0]["start"],
            "end": segs[-1]["end"],
            "text": text
        })
    # summarize each block
    out = []
    for b in blocks:
        out.append({
            "start": b["start"],
            "end": b["end"],
            "summary": summarize(b["text"])
        })
    return out
