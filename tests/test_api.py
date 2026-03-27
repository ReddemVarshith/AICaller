import pytest
from fastapi.testclient import TestClient
from backend.main import app
import builtins
import io

client = TestClient(app)

def test_root():
    response = client.get("/")
    assert response.status_code == 200
    assert response.json() == {"message": "JARVIS System is Online"}

# In a real environment, you would mock the OpenAI and ElevenLabs APIs.
# Here we just verify that the endpoints exist and handle requests.

def test_chat_audio_endpoint_validation():
    # Sending missing file should fail validation
    response = client.post("/api/chat/audio", data={"session_id": "test"})
    assert response.status_code == 422 # Unprocessable Entity

def test_chat_image_endpoint_validation():
    # Sending missing file should fail validation
    response = client.post("/api/chat/image", data={"session_id": "test", "prompt": "explain"})
    assert response.status_code == 422

def test_twilio_incoming():
    response = client.post("/api/twilio/incoming", data={"CallSid": "12345"})
    assert response.status_code == 200
    assert "xml" in response.headers["content-type"]
    assert b"JARVIS, your AI Tutor" in response.content

def test_twilio_process():
    response = client.post("/api/twilio/process", data={"CallSid": "12345", "SpeechResult": "Hello"})
    # Since it calls real Brain, it might fail without API keys if not mocked.
    # But it should return 200 and XML TwiML.
    assert response.status_code == 200
    assert "xml" in response.headers["content-type"]
