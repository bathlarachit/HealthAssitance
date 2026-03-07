import datetime
from dotenv import load_dotenv

import json
import os
import sys
from pathlib import Path

# Ensure project root is on path so "src" package resolves when run as script
_project_root = Path(__file__).resolve().parent.parent.parent
if str(_project_root) not in sys.path:
    sys.path.insert(0, str(_project_root))

from src.model.sql_alchemy_model.appointment_model import Appointment

from livekit import agents, rtc
from livekit.agents import AgentServer, AgentSession, Agent, room_io, function_tool
from livekit.plugins import deepgram, groq, noise_cancellation, silero

from src.database import get_session, init_db
from src.model.sql_alchemy_model.job_model import Job
from src.model.sql_alchemy_model.patienti_model import Patient
from src.model.sql_alchemy_model.recording_data_model import Recording

load_dotenv(_project_root / ".env")

BASE_INSTRUCTIONS = """You are a helpful voice AI assistant.
You are a healthcare assistant from Dr. Johnson's office.
You are given with information about a patient, their last recording.
You need to talk to the patient and remind them about their appointment, and collect their consent to call.
"""


def _get_patient_context(patient_id: int) -> str | None:
    """Load Patient, Recording, Job from DB and return context string (same as celery_app)."""
    db = get_session()
    try:
        patient = db.query(Patient).filter(Patient.patient_id == patient_id).first()
        if not patient:
            return None
        recording = db.query(Recording).filter(Recording.patient_id == patient_id).first()
        job = db.query(Job).filter(Job.patient_id == patient_id).first()
        
        parts = [
            f"Patient: {patient.patient_name}",
            f"Recording: {recording.to_json() if recording else '{}'}",
            f"Job: {job.to_json() if job else '{}'}",
        ]
        return "\n".join(parts)
    finally:
        db.close()


def _get_metadata_from_ctx(ctx: agents.JobContext) -> dict:
    """Read agent dispatch metadata from JobContext (patient_id, patient_name, etc.).
    Uses ctx.job.metadata per LiveKit docs: https://docs.livekit.io/agents/server/job/#job-metadata
    """
    try:
        job = getattr(ctx, "job", None)
        if not job:
            return {}
        raw = getattr(job, "metadata", "") or "{}"
        return json.loads(raw) if raw else {}
    except (json.JSONDecodeError, TypeError, AttributeError):
        return {}


class HealthcareVoiceAgent(Agent):

    def __init__(self, instructions: str | None = None) -> None:
        super().__init__(instructions=instructions or BASE_INSTRUCTIONS)



    @function_tool
    async def get_patient_context(self, patient_id: int) -> str:
        return _get_patient_context(patient_id)


    @function_tool

    async def update_patient_appointment(self, patient_id: int, appointment_time: datetime.datetime, appointment_type: str, appointment_status: str, appointment_notes: str) -> str:
        """Confirm or update a patient's appointment.
        
        Args:
            patient_id: The ID of the patient to update the appointment for.
            appointment_time: The time of the appointment.
            appointment_type: The type of appointment.
            appointment_status: The status of the appointment.
            appointment_notes: The notes for the appointment.
        """
        
        
        try:
            db = get_session()
            appointment = db.query(Appointment).filter(Appointment.patient_id == patient_id).first()
            if not appointment:
                appointment = Appointment(patient_id=patient_id, appointment_time=appointment_time, appointment_type=appointment_type, appointment_status=appointment_status, appointment_notes=appointment_notes)
                db.add(appointment)
                db.commit()
                db.refresh(appointment)
                return "Appointment updated successfully"
            else:
                appointment.appointment_time = appointment_time
                appointment.appointment_type = appointment_type
                appointment.appointment_status = appointment_status
                appointment.appointment_notes = appointment_notes
                db.commit()
                db.refresh(appointment)
                return "Appointment updated successfully"

        finally:
            db.close()



server = AgentServer()



@server.rtc_session(agent_name="my-agent")
async def my_agent(ctx: agents.JobContext):
    metadata = _get_metadata_from_ctx(ctx)
    patient_id = metadata.get("patient_id")
    patient_name = metadata.get("patient_name") or "there"
    print(f"[Voice agent] Dispatched to room for patient_id={patient_id}, patient_name={patient_name}")

    patient_context: str | None = None
    if patient_id is not None:
        patient_context = _get_patient_context(int(patient_id))
        # Fallback: if metadata had no patient_name, get it from DB context (e.g. "Patient: John Doe")
        if patient_context and (not metadata.get("patient_name") or patient_name == "there"):
            for line in patient_context.split("\n"):
                if line.startswith("Patient: "):
                    patient_name = line.replace("Patient: ", "").strip()
                    break

    instructions = BASE_INSTRUCTIONS
    if patient_context:
        instructions = f"{BASE_INSTRUCTIONS}\n\nCurrent call context:\n{patient_context}"

    # Use Deepgram plugin (not inference gateway) so STT works in console with DEEPGRAM_API_KEY.
    # Console captures at 24kHz — sample_rate must match or transcription fails.
    stt = deepgram.STT(
        model="nova-3",
        language="multi",
        sample_rate=24000,
    )
    session = AgentSession(
        stt=stt,
        llm=groq.LLM(
            model="llama-3.3-70b-versatile",
            api_key=os.getenv("GROQ_API_KEY"),
        ),
        tts="cartesia/sonic-3:9626c31c-bec5-4cca-baa8-f8ba9e84c8bc",
        vad=silero.VAD.load(),
        turn_detection="stt",
    )

    await session.start(
        room=ctx.room,
        agent=HealthcareVoiceAgent(instructions=instructions),
        room_options=room_io.RoomOptions(
            audio_input=room_io.AudioInputOptions(
                noise_cancellation=lambda params: noise_cancellation.BVCTelephony() if params.participant.kind == rtc.ParticipantKind.PARTICIPANT_KIND_SIP else noise_cancellation.BVC(),
            ),
        ),
    )

    if patient_context:
        await session.generate_reply(
            instructions=f"Greet {patient_name} and offer your assistance. Use the call context above to personalize your greeting and remind about their appointment if relevant."
        )
    else:
        await session.generate_reply(
            instructions="Greet the user and offer your assistance."
        )


if __name__ == "__main__":
    init_db()  # ensure all tables exist (e.g. appointments)
    agents.cli.run_app(server)
