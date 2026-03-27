import os
from groq import AsyncGroq
import logging

from config.settings import settings

logger = logging.getLogger(__name__)

# Initialize Async Groq client
client = AsyncGroq(api_key=settings.GROQ_API_KEY)

async def transcribe_audio(file_path: str) -> str:
    """
    Transcribes an audio file using OpenAI Whisper.
    """
    try:
        with open(file_path, "rb") as audio_file:
            transcript = await client.audio.transcriptions.create(
                model="whisper-large-v3",
                file=audio_file,
                response_format="text"
            )
        return transcript
    except Exception as e:
        logger.error(f"Error in STT: {e}")
        return ""
