import tempfile
import os
from fastapi import APIRouter, File, UploadFile, Form, Request, BackgroundTasks
from fastapi.responses import Response, JSONResponse

from services.speech_to_text import transcribe_audio
from services.ai_brain import brain
from services.text_to_speech import synthesize_speech
from services.image_vision import explain_image
from services.call_handler import handle_incoming_call, process_call_input

router = APIRouter()

@router.post("/chat/audio")
async def chat_with_audio(session_id: str = Form(...), file: UploadFile = File(...)):
    """
    Endpoint for the frontend to send user audio and get AI audio back.
    """
    # Save uploaded file temporarily
    with tempfile.NamedTemporaryFile(delete=False, suffix=".wav") as temp_audio:
        temp_audio.write(await file.read())
        temp_audio_path = temp_audio.name

    try:
        # STT
        user_text = await transcribe_audio(temp_audio_path)
        if not user_text:
            return JSONResponse(status_code=400, content={"error": "Could not understand audio"})

        # Brain generates response
        ai_reply = await brain.generate_response(session_id, user_text)

        # TTS
        audio_content = await synthesize_speech(ai_reply)

        # Return audio stream
        return Response(content=audio_content, media_type="audio/mpeg", headers={"X-Transcript": ai_reply, "X-User-Text": user_text})

    finally:
        if os.path.exists(temp_audio_path):
            os.remove(temp_audio_path)


@router.post("/chat/image")
async def chat_with_image(session_id: str = Form(...), prompt: str = Form("Explain this image."), file: UploadFile = File(...)):
    """
    Endpoint for analyzing images and responding with voice.
    """
    image_bytes = await file.read()
    
    # Vision
    ai_vision_reply = await explain_image(image_bytes, prompt)
    
    # Send through Brain to maintain conversational context
    # We prefix to tell the brain what the vision model saw
    context_prompt = f"I uploaded an image and you saw: '{ai_vision_reply}'. Please explain it nicely to me."
    final_reply = await brain.generate_response(session_id, context_prompt)
    
    # TTS
    audio_content = await synthesize_speech(final_reply)

    return Response(content=audio_content, media_type="audio/mpeg", headers={"X-Transcript": final_reply})


# Twilio Webhook Endpoints
@router.post("/twilio/incoming")
async def twilio_incoming(request: Request):
    return Response(content=await handle_incoming_call(request), media_type="application/xml")

@router.post("/twilio/process")
async def twilio_process(request: Request):
    return Response(content=await process_call_input(request), media_type="application/xml")
