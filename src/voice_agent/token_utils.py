"""
Generate LiveKit access tokens for browser-based voice testing.
When a participant joins with this token, the voice agent is dispatched to the room automatically.
"""
import os
import json
from livekit.api import AccessToken, VideoGrants
from livekit.protocol.room import RoomConfiguration
from livekit.protocol.agent_dispatch import RoomAgentDispatch

# Must match the agent_name in voice_agent.py
AGENT_NAME = "my-agent"


def create_browser_call_token(
    room_name: str = "local-test",
    participant_identity: str = "browser-user",
    participant_name: str = "Local Tester",
    metadata: str | None = None,
) -> str:
    """
    Create a JWT that lets a participant join the room and dispatches the voice agent.
    Use this for local testing: open the browser app, get this token, join → agent joins and you can talk.
    """
    api_key = os.getenv("LIVEKIT_API_KEY")
    api_secret = os.getenv("LIVEKIT_API_SECRET")
    if not api_key or not api_secret:
        raise ValueError("LIVEKIT_API_KEY and LIVEKIT_API_SECRET must be set")

    agent_dispatch = RoomAgentDispatch(
        agent_name=AGENT_NAME,
        metadata=metadata or "{}",
    )
    room_config = RoomConfiguration(agents=[agent_dispatch])

    token = (
        AccessToken(api_key=api_key, api_secret=api_secret)
        .with_identity(participant_identity)
        .with_name(participant_name)
        .with_grants(VideoGrants(room_join=True, room=room_name))
        .with_room_config(room_config)
    )
    return token.to_jwt()


def create_browser_call_token_for_patient(patient_id: int, patient_name: str) -> str:
    """
    Create a token with patient context in metadata so the agent can use it (e.g. from JobContext).
    Use when simulating a "call" for a specific patient from Celery/local testing.
    """
    metadata = json.dumps({"patient_id": patient_id, "patient_name": patient_name})
    return create_browser_call_token(
        room_name=f"local-test-{patient_id}",
        participant_identity=f"patient-{patient_id}",
        participant_name=patient_name,
        metadata=metadata,
    )
