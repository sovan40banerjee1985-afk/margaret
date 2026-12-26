import logging
from fastapi import HTTPException as Err
from app.voice import audio_manager,speech_to_text,text_to_speech
from app.services import session_service
def transcribe(db,session_id,data):
    if session_service.get(db,session_id).status!="active": raise Err(409,"Session has ended")
    db.commit()
    try: audio_manager.check(data)
    except ValueError as e: raise Err(422,str(e))
    try: text=speech_to_text.transcribe(data)
    except Exception:
        logging.exception("transcription failed"); raise Err(503,"Speech recognition is unavailable")
    if not text: raise Err(422,"No speech was recognised")
    return text[:1000]
def speak(db,session_id,message_id):
    m=next((m for m in session_service.get(db,session_id).messages if m.id==message_id and m.role=="margaret"),None)
    if not m: raise Err(404,"Reply not found")
    db.commit()
    try: return text_to_speech.synthesize(m.content)
    except Exception:
        logging.exception("speech failed"); raise Err(503,"Speech output is unavailable")
