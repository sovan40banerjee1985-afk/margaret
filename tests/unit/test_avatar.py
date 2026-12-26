import io,wave
from app.avatar.lipsync import mouth_cues
def test_mouth_cues():
    b=io.BytesIO()
    with wave.open(b,"wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(1000); w.writeframes(bytes(100)+b"\xff\x3f"*50)
    assert mouth_cues(b.getvalue())=="09"
