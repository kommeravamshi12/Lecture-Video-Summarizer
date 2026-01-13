import os
from typing import List

def keywords_stub(text: str) -> List[str]:
    return ["microservices", "speech-to-text", "transformers", "summarization", "kubernetes"]

def keywords_keybert(text: str) -> List[str]:
    from keybert import KeyBERT
    kw_model = KeyBERT()
    kws = kw_model.extract_keywords(text, top_n=8)
    return [k for k, score in kws]

def extract_keywords(text: str) -> List[str]:
    mode = os.getenv("KEYWORDS_MODE", "stub").lower()
    if mode == "keybert":
        return keywords_keybert(text)
    return keywords_stub(text)
