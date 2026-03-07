import datetime
import json
import sys
from pathlib import Path

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.ext.declarative import declarative_base

# Ensure project root is on path so "src" package resolves
_project_root = Path(__file__).resolve().parent.parent
if str(_project_root) not in sys.path:
    sys.path.insert(0, str(_project_root))

from src.model.sql_alchemy_model.job_model import Job
from src.model.sql_alchemy_model.patienti_model import Patient
from src.model.sql_alchemy_model.appointment_model import Appointment
from src.model.sql_alchemy_model.recording_data_model import Base, Recording as RecordingRow
from src.parser.json_parser import read_json_file


DATABASE_URL="sqlite:///database.db"

engine = create_engine(DATABASE_URL, echo=True)
Session_local = sessionmaker(bind=engine)

def init_db():
    Base.metadata.create_all(bind=engine)



def get_session():
    return Session_local()

def populate_db_with_test_data():
    db = get_session()
   
    patient = Patient(patient_name="John Doe", patient_number="+1-555-0101")
    db.add(patient)
    db.commit()
    db.refresh(patient)

    job = Job(patient_id=patient.patient_id, proposed_time=datetime.datetime(2026, 3, 1, 10, 0, 0), status="pending")
    
    recording = RecordingRow(patient_id=patient.patient_id, last_call_time=datetime.datetime(2026, 3, 1, 10, 0, 0), json_blob=json.dumps(read_json_file("recording.json")))

  
    db.add(job)
    db.add(recording)
    db.commit()
    db.close()



def add_test_patient():
    db = get_session()
   
    patient = Patient(patient_name="Stive Smith", patient_number="+1-555-0101")
    db.add(patient)
    db.commit()
    db.refresh(patient)






if __name__ == "__main__":
    init_db()
    #add_test_patient()
    #populate_db_with_test_data()