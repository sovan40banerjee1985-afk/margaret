import uuid
from fastapi import APIRouter,Body,Response
from app.api.dependencies import DB
from app.avatar.lipsync import mouth_cues
from app.services import voice_service as svc
router=APIRouter()
@router.post("/sessions/{i}/voice")
def transcribe(i:uuid.UUID,db:DB,audio:bytes=Body(media_type="application/octet-stream")):
    return {"text":svc.transcribe(db,i,audio)}
@router.get("/sessions/{i}/messages/{message_id}/audio")
def speak(i:uuid.UUID,message_id:uuid.UUID,db:DB):
    wav=svc.speak(db,i,message_id)
    return Response(wav,media_type="audio/wav",headers={"X-Mouth-Cues":mouth_cues(wav)})
