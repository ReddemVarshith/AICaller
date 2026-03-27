from twilio.twiml.voice_response import VoiceResponse, Gather
from fastapi import Request
import logging
from .ai_brain import brain

logger = logging.getLogger(__name__)

async def handle_incoming_call(request: Request) -> str:
    """
    Handles the initial Twilio voice webhook when a user calls.
    """
    form_data = await request.form()
    call_sid = form_data.get("CallSid", "unknown_session")
    
    response = VoiceResponse()
    
    # Welcome message with ElevenLabs or basic Twilio TTS. 
    # For now, using Twilio native TTS for fast response, OR we can play ElevenLabs audio URLs if we host them
    # For simplicity, we use Gather with Twilio Alice voice as prompt.
    gather = Gather(input='speech', action='/api/twilio/process', timeout=3, hints="speak in english, telugu, hindi")
    gather.say("Hello. I am JARVIS, your AI Tutor. What would you like to learn today?", voice='alice')
    response.append(gather)
    
    return str(response)

async def process_call_input(request: Request) -> str:
    """
    Processes speech from Twilio Gather and replies.
    """
    form_data = await request.form()
    call_sid = form_data.get("CallSid", "unknown_session")
    speech_result = form_data.get("SpeechResult", "")
    
    logger.info(f"Twilio Call {call_sid} - Speech: {speech_result}")
    
    response = VoiceResponse()
    
    if speech_result:
        # Pass transcript to Brain
        ai_reply = await brain.generate_response(call_sid, speech_result)
        
        # Here we ideally play the realistic audio via TTS URL. 
        # But since we stream bytes in text_to_speech, we'd need an endpoint that returns the audio stream.
        # For now, we will respond with basic Twilio speech OR just redirect to another gather.
        
        gather = Gather(input='speech', action='/api/twilio/process', timeout=3)
        # Quick hack: Read the response using Alice voice. 
        # Advanced: create endpoint /api/audio/{text_id} and use <Play>https://ngrok/api/audio/id</Play>
        gather.say(ai_reply, voice='alice')
        response.append(gather)
    else:
        response.say("I didn't hear anything. Please try again.")
        response.redirect('/api/twilio/incoming')
        
    return str(response)
