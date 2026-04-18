import json
import base64
import asyncio
import websockets
from app.core.config import settings
from app.core.logger import logger

class ElevenLabsTTSService:
    def __init__(self, voice_id="EXAVITQu4vr4xnSDxMaL"): # Example voice ID
        self.api_key = settings.elevenlabs_api_key
        self.voice_id = voice_id
        # Use simple POST for text to speech if websocket isn't needed, but WebSocket is best for real-time.
        # Below is an implementation of ElevenLabs conversational streaming if available, 
        # or simplified standard HTTP request to their /text-to-speech/{voice_id}/stream API.
        pass

    async def generate_audio_stream(self, text: str, callback_on_audio):
        """
        Takes LLM generated text and streams back TTS audio bytes.
        """
        if not self.api_key:
            logger.warning("ElevenLabs API key not set.")
            return

        # Note: ElevenLabs offers a websocket endpoint for low latency streaming:
        # wss://api.elevenlabs.io/v1/text-to-speech/{voice_id}/stream-input
        url = f"wss://api.elevenlabs.io/v1/text-to-speech/{self.voice_id}/stream-input?model_id=eleven_turbo_v2"
        
        headers = {
            "xi-api-key": self.api_key
        }

        try:
            # We connect per response generation for simplicity, but could pool connections.
            async with websockets.connect(url, extra_headers=headers) as ws:
                # Send text request
                payload = {
                    "text": text,
                    "voice_settings": {"stability": 0.5, "similarity_boost": 0.8},
                    "try_trigger_generation": True
                }
                await ws.send(json.dumps(payload))
                
                # Close the input stream to tell ElevenLabs we are done sending text for this batch
                await ws.send(json.dumps({"text": ""}))

                # Receive audio
                while True:
                    try:
                        response = await ws.recv()
                        data = json.loads(response)
                        if data.get("audio"):
                            audio_bytes = base64.b64decode(data["audio"])
                            await callback_on_audio(audio_bytes)
                        if data.get("isFinal"):
                            break
                    except websockets.exceptions.ConnectionClosed:
                        break

            logger.debug(f"Finished generating TTS for text length: {len(text)}")
            
        except Exception as e:
            logger.error(f"Error in ElevenLabs TTS: {e}")
