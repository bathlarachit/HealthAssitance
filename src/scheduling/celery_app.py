from celery import Celery

from src.model.sql_alchemy_model.job_model import Job
from src.model.sql_alchemy_model.patienti_model import Patient
from src.model.sql_alchemy_model.recording_data_model import Recording
from src.database import get_session
from src.ai.client_factory import get_client
from dotenv import load_dotenv

import os
import webbrowser
from urllib.parse import quote

load_dotenv()

MODEL_NAME = os.getenv("MODEL_NAME")
app = Celery('scheduler', broker='redis://localhost:6379/0', backend='redis://localhost:6379/0')
app.conf.enable_utc = True
app.conf.timezone = "UTC"


system_prompt = """
You are a healthcare assistant. 
You are given with information about a patient, their last recording. 
you need to talk to the patient and remind them about their appointment, and collect their consent to call.
Do not says all things at one go, take it one by one.

You need to be polite and professional.
You need to be concise and to the point.
You need to be friendly and engaging.
"""




@app.task(name='schedule_call')
def schedule_call(patient_id, recording_json=None):
    db = get_session()
    patient = db.query(Patient).filter(Patient.patient_id == patient_id).first()
    recording_row = db.query(Recording).filter(Recording.patient_id == patient_id).first()
    job = db.query(Job).filter(Job.patient_id == patient_id).first()
    if not patient:
        print(f"Patient {patient_id} not found")
        return
    # Use passed-in recording JSON (includes time_in_utc) when available, else DB row
    recording_for_context = recording_json if recording_json else (recording_row.to_json() if recording_row else "{}")
    # Context Generation
    context = f"""
    {system_prompt}
    {patient.patient_name}
    {recording_for_context}
    {job.to_json() if job else '{}'}
    """

    # client = get_client()
    # response = client.models.generate_content(
    #     model=MODEL_NAME,
    #     contents=context,
    #     config={
    #         "response_mime_type": "text/plain",
    #     }
    # )
    # print(response.text)

    # Local browser test: initiate "call" by opening the browser (mimics placing a call to the patient)
    if os.getenv("LOCAL_BROWSER_TEST"):
        base = os.getenv("BROWSER_TEST_BASE_URL", "http://localhost:8000")
        url = f"{base}?patient_id={patient_id}&patient_name={quote(patient.patient_name)}&auto_join=1"
        webbrowser.open(url)
        print(f"\n[Local browser test] Opened browser to mimic call for patient {patient.patient_name}")
    db.close()
    print(f"Scheduling call for patient {patient.patient_name}")

