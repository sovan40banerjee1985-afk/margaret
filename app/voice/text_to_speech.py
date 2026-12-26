import io,os,wave
from functools import lru_cache
@lru_cache
def voice():
    from piper import PiperVoice
    return PiperVoice.load(os.getenv("PIPER_MODEL","/voices/en_US-lessac-medium.onnx"))
def synthesize(text):
    out=io.BytesIO()
    with wave.open(out,"wb") as w: voice().synthesize_wav(text,w)
    return out.getvalue()
