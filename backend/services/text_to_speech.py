import httpx
import logging
from config.settings import settings

logger = logging.getLogger(__name__)

ELEVENLABS_VOICE_ID = "EXAVITQu4vr4xnSDxMaL" # Rachel voice (placeholder)

async def synthesize_speech(text: str, language: str = "en") -> bytes:
    """
    Converts text to speech using ElevenLabs API.
    """
    url = f"https://api.elevenlabs.io/v1/text-to-speech/{ELEVENLABS_VOICE_ID}"
    
    headers = {
        "Accept": "audio/mpeg",
        "Content-Type": "application/json",
        "xi-api-key": settings.ELEVENLABS_API_KEY
    }
    
    data = {
        "text": text,
        "model_id": "eleven_multilingual_v2",
        "voice_settings": {
            "stability": 0.5,
            "similarity_boost": 0.75
        }
    }
    
    try:
        async with httpx.AsyncClient() as client:
            response = await client.post(url, json=data, headers=headers, timeout=30.0)
            response.raise_for_status()
            return response.content
    except Exception as e:
        logger.error(f"Error in TTS: {e}")
        return b""
