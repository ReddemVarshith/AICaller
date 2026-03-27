import streamlit as st
import requests
import uuid
import io

# Helper to generate unique session IDs
if "session_id" not in st.session_state:
    st.session_state["session_id"] = str(uuid.uuid4())
if "chat_history" not in st.session_state:
    st.session_state["chat_history"] = []

API_URL = "http://localhost:8000/api"

st.set_page_config(page_title="JARVIS - AI Voice Tutor", layout="centered", page_icon="🤖")

st.title("🤖 JARVIS - Real-Time AI Voice Tutor")
st.markdown("Interact via voice or text. Upload images for visual explanations.")

# Sidebar for settings
st.sidebar.header("Tutor Settings")
language = st.sidebar.selectbox("Preferred Language", ["Auto-Detect", "English", "Telugu", "Hindi"])
difficulty = st.sidebar.selectbox("Difficulty Mode", ["Beginner", "Intermediate", "Advanced"])

# Provide instructions in prompt
system_instructions = f"Speak in {language} if possible. Explain at a {difficulty} level."

# The main chat interface
for chat in st.session_state["chat_history"]:
    with st.chat_message(chat["role"]):
        st.write(chat["content"])
        if chat.get("audio"):
            st.audio(chat["audio"])

# Audio Input
audio_value = st.audio_input("Speak to JARVIS")
# Image Input
uploaded_image = st.file_uploader("Upload an image to discuss", type=["png", "jpg", "jpeg"])

if audio_value is not None:
    # We only process if it's a new audio (Streamlit re-runs on state change, we need to handle this)
    # st.audio_input returns a new bytes-like object when recorded
    
    # We use a trick: only if not already processed in history
    # Standard Streamlit behaviour: audio_value clears or stays. We'll add a button to 'Send' or process automatically.
    # Actually st.audio_input acts like a submit.
    pass

st.markdown("### Or send an explicit request:")
prompt_text = st.text_input("Ask a question about the image or general topic (optional if speaking):", placeholder="Summarize the image...")

col1, col2 = st.columns([1, 1])

with col1:
    send_audio = st.button("Send Audio to JARVIS", use_container_width=True)
with col2:
    send_image = st.button("Send Image to JARVIS", use_container_width=True)

if send_audio and audio_value:
    with st.spinner("Processing voice..."):
        files = {"file": ("audio.wav", audio_value.getvalue(), "audio/wav")}
        data = {"session_id": st.session_state["session_id"]}
        
        try:
            response = requests.post(f"{API_URL}/chat/audio", files=files, data=data)
            if response.status_code == 200:
                transcript = response.headers.get("X-Transcript", "Response generated.")
                user_text = response.headers.get("X-User-Text", "Audio received.")
                
                audio_bytes = response.content
                
                # Update history
                st.session_state["chat_history"].append({"role": "user", "content": f"🗣️ {user_text}"})
                st.session_state["chat_history"].append({"role": "assistant", "content": transcript, "audio": audio_bytes})
                
                st.rerun()
            else:
                st.error("Error connecting to JARVIS API.")
        except Exception as e:
            st.error(f"Connection failed: {e}")

if send_image and uploaded_image:
    with st.spinner("Analyzing image..."):
        # Combine instructions
        final_prompt = f"{prompt_text}. {system_instructions}"
        files = {"file": (uploaded_image.name, uploaded_image.getvalue(), uploaded_image.type)}
        data = {"session_id": st.session_state["session_id"], "prompt": final_prompt}
        
        try:
            response = requests.post(f"{API_URL}/chat/image", files=files, data=data)
            if response.status_code == 200:
                transcript = response.headers.get("X-Transcript", "Image explained.")
                audio_bytes = response.content
                
                st.session_state["chat_history"].append({"role": "user", "content": f"📷 Uploaded Image: {prompt_text}"})
                st.session_state["chat_history"].append({"role": "assistant", "content": transcript, "audio": audio_bytes})
                
                st.rerun()
            else:
                st.error("Error connecting to JARVIS API.")
        except Exception as e:
            st.error(f"Connection failed: {e}")
