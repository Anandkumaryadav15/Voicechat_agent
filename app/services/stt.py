import json
import asyncio
import websockets
from app.core.config import settings
from app.core.logger import logger

class DeepgramSTTService:
    def __init__(self):
        self.api_key = settings.deepgram_api_key
        # Connect via WebSocket for streaming audio
        self.url = "wss://api.deepgram.com/v1/listen?encoding=linear16&sample_rate=16000&channels=1&interim_results=true"

    async def connect(self, callback_on_text):
        """
        Connects to Deepgram and listens for an audio stream.
        callback_on_text will be called on final transcriptions.
        """
        if not self.api_key:
            logger.warning("Deepgram API Key not set. STT will fail.")
            return

        extra_headers = {
            'Authorization': f'Token {self.api_key}'
        }

        try:
            self.ws = await websockets.connect(self.url, extra_headers=extra_headers)
            logger.info("Connected to Deepgram STT stream.")

            asyncio.create_task(self._receive_messages(callback_on_text))

        except Exception as e:
            logger.error(f"Failed to connect to Deepgram: {e}")

    async def _receive_messages(self, callback_on_text):
        try:
            async for message in self.ws:
                data = json.loads(message)
                if 'channel' in data:
                    alternatives = data['channel']['alternatives']
                    if alternatives:
                        transcript = alternatives[0]['transcript']
                        is_final = data['is_final']
                        if is_final and transcript.strip():
                            logger.debug(f"STT Transcript: {transcript}")
                            await callback_on_text(transcript)
        except websockets.exceptions.ConnectionClosed:
            logger.info("Deepgram connection closed.")
        except Exception as e:
            logger.error(f"Error receiving from Deepgram: {e}")

    async def send_audio(self, audio_chunk: bytes):
        """Send raw audio bytes to Deepgram."""
        if hasattr(self, 'ws') and self.ws.open:
            await self.ws.send(audio_chunk)

    async def close(self):
        if hasattr(self, 'ws') and self.ws.open:
            await self.ws.send(b'') # Send empty byte to indicate end of stream
            await self.ws.close()
            logger.info("Closed Deepgram stream.")
