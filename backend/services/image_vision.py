import base64
from groq import AsyncGroq
import logging
from config.settings import settings

logger = logging.getLogger(__name__)
client = AsyncGroq(api_key=settings.GROQ_API_KEY)

async def explain_image(image_bytes: bytes, prompt: str = "Explain this image like a teacher.") -> str:
    """
    Uses OpenAI Vision to explain diagrams, notes, or screenshots.
    """
    base64_image = base64.b64encode(image_bytes).decode('utf-8')
    
    try:
        response = await client.chat.completions.create(
            model="llama-3.2-11b-vision-preview",
            messages=[
                {
                    "role": "system",
                    "content": "You are JARVIS, a helpful AI tutor. Briefly explain the uploaded image. Keep your explanation under 150 words and use simple language."
                },
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": prompt},
                        {
                            "type": "image_url",
                            "image_url": {
                                "url": f"data:image/jpeg;base64,{base64_image}"
                            }
                        }
                    ]
                }
            ],
            max_tokens=300,
        )
        return response.choices[0].message.content
        
    except Exception as e:
        logger.error(f"Error in Vision API: {e}")
        return "I could not analyze the image clearly."
