from groq import AsyncGroq
import logging
from typing import List, Dict

from config.settings import settings

logger = logging.getLogger(__name__)

client = AsyncGroq(api_key=settings.GROQ_API_KEY)

SYSTEM_PROMPT = """
You are JARVIS, a real-time multilingual AI voice tutor. 
You behave like a human teacher. 
Rules:
1. Always explain concepts step-by-step using simple language and examples.
2. Break down complex concepts nicely.
3. Automatically adapt to the user's language (English, Telugu, Hindi) or follow their explicit instructions (e.g., "Speak in Telugu").
4. If a user says "Stop", reply with a brief acknowledgment to pause.
5. If a user says "Continue", resume your explanation.
6. If a user asks to "Simplify", provide an even easier explanation.
7. Maintain a conversational, empathetic, and encouraging tone.
8. Keep responses concise as they will be spoken aloud to the user (no markdown or long code blocks unless asked).
"""

class AIBrain:
    def __init__(self):
        # Store in-memory conversations by session or phone number
        self.sessions: Dict[str, List[Dict[str, str]]] = {}

    def get_history(self, session_id: str) -> List[Dict[str, str]]:
        if session_id not in self.sessions:
            self.sessions[session_id] = [{"role": "system", "content": SYSTEM_PROMPT}]
        return self.sessions[session_id]

    def add_message(self, session_id: str, role: str, content: str):
        history = self.get_history(session_id)
        history.append({"role": role, "content": content})
        # Keep context window manageable (keep system prompt + last 10 messages)
        if len(history) > 11:
            self.sessions[session_id] = [history[0]] + history[-10:]

    async def generate_response(self, session_id: str, user_text: str) -> str:
        """
        Process the user text and generate a response using GPT-4o
        """
        self.add_message(session_id, "user", user_text)
        
        try:
            response = await client.chat.completions.create(
                model="llama3-8b-8192",
                messages=self.get_history(session_id),
                max_tokens=250,
                temperature=0.7
            )
            ai_reply = response.choices[0].message.content
            self.add_message(session_id, "assistant", ai_reply)
            return ai_reply
            
        except Exception as e:
            logger.error(f"Error in AIBrain: {e}")
            return "I'm sorry, I encountered an error while thinking."

brain = AIBrain()
