import io,os
from functools import lru_cache
@lru_cache
def model():
    from faster_whisper import WhisperModel
    return WhisperModel(os.getenv("WHISPER_MODEL","base.en"),device="cpu",compute_type="int8")
def transcribe(data):
    segments,_=model().transcribe(io.BytesIO(data))
    return " ".join(s.text.strip() for s in segments)
