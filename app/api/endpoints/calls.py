from fastapi import APIRouter, Request, Response, WebSocket, WebSocketDisconnect
from fastapi.responses import HTMLResponse
from app.services.telephony import telephony_service
from app.services.stt import DeepgramSTTService
from app.services.tts import ElevenLabsTTSService
from app.services.agent import VoiceAgent, memory_service
from app.core.logger import logger
from app.models.database import SessionLocal
from app.models.call_log import CallLog
from textblob import TextBlob
import json
import time

router = APIRouter()
voice_agent = VoiceAgent()

@router.post("/handle-call")
async def handle_call(request: Request):
    """
    Endpoint for Twilio voice webhook.
    Returns TwiML.
    """
    host = request.headers.get("host", "localhost:8000")
    twiml = telephony_service.handle_incoming_call(host)
    return Response(content=twiml, media_type="text/xml")

@router.websocket("/stream")
async def stream_audio(websocket: WebSocket):
    """
    WebSocket to handle bi-directional audio stream (e.g. bridging Twilio <Connect>).
    """
    await websocket.accept()
    session_id = f"stream_{id(websocket)}"
    call_start_time = time.time()
    logger.info(f"Accepted WebSocket connection. Session ID: {session_id}")
    
    stt = DeepgramSTTService()
    tts = ElevenLabsTTSService()
    
    async def on_stt_text(text: str):
        # We got transcribed text from STT
        logger.info(f"[{session_id}] Text recognized: {text}")
        
        # Send text to LLM
        response_text = await voice_agent.generate_response(session_id, text)
        logger.info(f"[{session_id}] LLM Response: {response_text}")
        
        # Generate Audio
        async def on_tts_audio(audio_chunk: bytes):
            # Send TTS audio back through our stream websocket (Twilio expects base64 or raw bytes depending on format)
            # Twilio Media streams expect JSON payload w/ base64 payload
            import base64
            media_message = {
                "event": "media",
                "media": {
                    "payload": base64.b64encode(audio_chunk).decode('utf-8')
                }
            }
            await websocket.send_text(json.dumps(media_message))
            
        await tts.generate_audio_stream(response_text, on_tts_audio)
    
    await stt.connect(on_stt_text)

    try:
        while True:
            message = await websocket.receive_text()
            data = json.loads(message)
            
            if data["event"] == "connected":
                logger.info(f"[{session_id}] Call connected.")
            elif data["event"] == "start":
                logger.info(f"[{session_id}] Stream started.")
            elif data["event"] == "media":
                import base64
                audio_payload = base64.b64decode(data["media"]["payload"])
                # Feed raw audio to Deepgram
                await stt.send_audio(audio_payload)
            elif data["event"] == "stop":
                logger.info(f"[{session_id}] Stream stopped.")
                break
                
    except WebSocketDisconnect:
        logger.info(f"[{session_id}] WebSocket disconnected.")
    except Exception as e:
        logger.error(f"[{session_id}] WebSocket error: {e}")
    finally:
        await stt.close()
        
        # Calculate duration and save to database
        duration = time.time() - call_start_time
        
        # Fetch conversation from memory to compile sentiment and transcript
        try:
            history = memory_service.get_session_history(session_id)
            messages = history.messages
            
            transcript_lines = []
            user_text = ""
            
            for msg in messages:
                role = "User" if msg.type == "human" else "Agent"
                content = str(msg.content)
                transcript_lines.append(f"{role}: {content}")
                if role == "User":
                    user_text += " " + content
                    
            transcript = "\n".join(transcript_lines)
            
            # Simple sentiment polarity: -1.0 (negative) to 1.0 (positive)
            sentiment_val = TextBlob(user_text).sentiment.polarity if user_text else 0.0
            
            # Use a separate DB session for the finally block
            db = SessionLocal()
            try:
                new_log = CallLog(
                    session_id=session_id,
                    transcript=transcript,
                    sentiment_score=sentiment_val,
                    duration_seconds=duration
                )
                db.add(new_log)
                db.commit()
                logger.info(f"[{session_id}] Saved call log successfully.")
            finally:
                db.close()
                
        except Exception as e:
            logger.error(f"[{session_id}] Failed to save call log: {e}")

@router.get("/logs")
def get_call_logs(limit: int = 50):
    """
    Fetch the latest call logs from the database for the reporting dashboard.
    """
    db = SessionLocal()
    try:
        logs = db.query(CallLog).order_by(CallLog.created_at.desc()).limit(limit).all()
        return logs
    finally:
        db.close()
