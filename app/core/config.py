import os
from typing import Optional
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    # API
    host: str = "0.0.0.0"
    port: int = 8000
    environment: str = "development"
    
    # Twilio
    twilio_account_sid: Optional[str] = None
    twilio_auth_token: Optional[str] = None
    twilio_phone_number: Optional[str] = None

    # OpenAI (Kept for embeddings)
    openai_api_key: Optional[str] = None
    
    # Groq (Core Chat Engine)
    groq_api_key: Optional[str] = None

    # Deepgram
    deepgram_api_key: Optional[str] = None

    # ElevenLabs
    elevenlabs_api_key: Optional[str] = None

    # Redis
    redis_url: str = "redis://localhost:6379/0"

    # Vector DB (Pinecone)
    pinecone_api_key: Optional[str] = None
    pinecone_env: Optional[str] = None
    
    # Observability
    log_level: str = "INFO"

    class Config:
        env_file = ".env"

settings = Settings()
