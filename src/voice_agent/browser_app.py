"""
Minimal API for local browser voice testing.
Run with: uvicorn src.voice_agent.browser_app:app --reload
Then open http://localhost:8000 and allow microphone to talk to the agent.
"""
import os
from pathlib import Path

from fastapi import FastAPI, Query
from fastapi.responses import HTMLResponse, FileResponse
from dotenv import load_dotenv

from src.voice_agent.token_utils import create_browser_call_token, create_browser_call_token_for_patient

load_dotenv()

app = FastAPI(title="Health Agent – Browser Voice Test")

LIVEKIT_WS_URL = os.getenv("LIVEKIT_URL", "wss://healthagent-fmi3zo8r.livekit.cloud")


@app.get("/api/token")
def get_token(
    room: str = Query(default="local-test", description="LiveKit room name"),
    identity: str = Query(default="browser-user", description="Participant identity"),
    name: str = Query(default="Local Tester", description="Display name"),
):
    """Return a JWT that joins the room and dispatches the voice agent."""
    token = create_browser_call_token(
        room_name=room,
        participant_identity=identity,
        participant_name=name,
    )
    return {
        "token": token,
        "url": LIVEKIT_WS_URL,
        "room": room,
    }


@app.get("/api/token/patient/{patient_id}")
def get_token_for_patient(
    patient_id: int,
    patient_name: str = Query(default="Test Patient", description="Patient display name"),
):
    """Return a token for simulating a call as a specific patient (e.g. from Celery/local test)."""
    token = create_browser_call_token_for_patient(
        patient_id=patient_id,
        patient_name=patient_name,
    )
    return {
        "token": token,
        "url": LIVEKIT_WS_URL,
        "room": f"local-test-{patient_id}",
    }


@app.get("/", response_class=HTMLResponse)
def index():
    """Serve the browser voice test page."""
    html_path = Path(__file__).parent / "browser_room.html"
    return FileResponse(html_path)
