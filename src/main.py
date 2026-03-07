import datetime
import json
from re import I
import sys
from pathlib import Path

# Ensure project root is on path so "src" package resolves (for celery_app's src.model imports)
_project_root = Path(__file__).resolve().parent.parent
if str(_project_root) not in sys.path:
    sys.path.insert(0, str(_project_root))

from src.model.sql_alchemy_model.patienti_model import Patient
from src.database import RecordingRow, get_session
from src.compilance.compliance_check import ComplianceCheck
from src.model.compliance_builder import compliance_builder
from src.parser.json_parser import read_json_file
from src.model.recording import Recording
from src.scheduling.celery_app import schedule_call






def run_flow():

    path = "/Users/rachit.bathla/personal/HealthAssitance/recording.json"
    json_data = read_json_file(path)
    recording = Recording.from_json(json_data)

    print(recording)

    compliance_request = compliance_builder(recording)
    print(compliance_request)

    compliance_result = ComplianceCheck().check(compliance_request)
    print(compliance_result)
    if compliance_result.is_compliant:
        print("Call is compliant")
        # Store in DB
        db  = get_session()
        patient = db.query(Patient).filter(Patient.patient_number == recording.patient_phone).first()
        if patient is None:
            print("Patient not found for phone:", recording.patient_phone)
            db.close()
            return
        patient_id = patient.patient_id
        last_call_time = recording.time_in_utc if recording.time_in_utc else datetime.datetime.now(datetime.timezone.utc)
        recording_row = RecordingRow(patient_id=patient_id, last_call_time=last_call_time, json_blob=recording.model_dump_json())
        db.add(recording_row)
        db.commit()
        db.close()

        schedule_call.apply_async(
            args=[patient_id],
            kwargs={"recording_json": recording.model_dump_json()},
            eta=compliance_request.proposed_time,
        )

    else:
        print("Call is not compliant")
        print(compliance_result.policy_results)





if __name__ == "__main__":
    # schedule_call.apply_async(
    #     args=[1], 
    #     countdown=5
    #     )

    run_flow()

