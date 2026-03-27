import sys
import os
backend_dir = os.path.dirname(os.path.abspath(__file__))
project_dir = os.path.dirname(backend_dir)
sys.path.append(backend_dir)
sys.path.append(project_dir)

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import uvicorn

from config.settings import settings
from routes.api import router as api_router

app = FastAPI(title="JARVIS AI Tutor API", version="1.0.0")

# Setup CORS so Streamlit page or React client can interact
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["X-Transcript", "X-User-Text"]
)

app.include_router(api_router, prefix="/api")

@app.get("/")
def root():
    return {"message": "JARVIS System is Online"}

if __name__ == "__main__":
    uvicorn.run("main:app", host=settings.HOST, port=settings.APP_PORT, reload=True)
