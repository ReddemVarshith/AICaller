# JARVIS - Real-Time Multilingual AI Voice Tutor

JARVIS is a real-time, multilingual AI assistant designed to act as a human-like teacher. It supports voice-based web interaction, image analysis, and phone calls via Twilio.

## 🚀 Features
- **Real-Time Voice Conversation:** Uses OpenAI Whisper for fast Speech-to-Text and ElevenLabs for realistic Text-to-Speech.
- **Teacher Mode:** Explains concepts step-by-step with adjustable difficulties and language support (English, Telugu, Hindi).
- **Image Understanding:** Upload a diagram or screenshot, and JARVIS will explain it verbally.
- **Call-Based Interaction:** Dial your Twilio number to converse with JARVIS seamlessly.

## 📋 Prerequisites
- Python 3.10+
- Groq API Key
- ElevenLabs API Key
- Twilio Account SID & Auth Token (for call functionality)

## 🛠️ Setup Instructions

### 1. Clone the repository and navigate inside
```bash
cd jarvis
```

### 2. Create a virtual environment and install dependencies
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 3. Environment Variables
Edit the `.env` file in the root directory and add your keys:
```env
GROQ_API_KEY=your_groq_api_key
ELEVENLABS_API_KEY=your_elevenlabs_api_key
TWILIO_ACCOUNT_SID=your_twilio_account
TWILIO_AUTH_TOKEN=your_twilio_auth_token
```

## 🏃 Testing the Application Locally

The project consists of two parts: the FastAPI backend and the Streamlit frontend.

### Terminal 1: Start the Backend (FastAPI)
```bash
cd backend
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```
*API runs at http://localhost:8000*

### Terminal 2: Start the Frontend (Streamlit)
```bash
cd frontend
streamlit run app.py
```
*UI runs at http://localhost:8501*

---

## 📞 Twilio Call Setup (Optional)
To test phone calls, you need to expose your local FastAPI server to the internet.

1. Install and run `ngrok`:
```bash
ngrok http 8000
```
2. Note the HTTPS URL (e.g., `https://abcdef123.ngrok.io`).
3. Go to Twilio -> Phone Numbers -> Active Numbers.
4. Set the **"A call comes in"** Webhook to:
   `https://abcdef123.ngrok.io/api/twilio/incoming` (HTTP POST)

Now, dial the Twilio number to talk to JARVIS!

## 🧪 Running Tests
We use `pytest` for endpoint validation.
```bash
pytest tests/
```

## 🏗️ Deployment
For production, you can deploy:
- **Backend**: Render, Railway, or AWS EC2 (using Gunicorn with Uvicorn workers).
- **Frontend**: Streamlit Community Cloud or Vercel.

Ensure environment variables are configured in the cloud dashboard.
