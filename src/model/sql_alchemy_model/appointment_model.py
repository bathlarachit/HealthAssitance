import datetime
import sys
from pathlib import Path

from sqlalchemy import Column, ForeignKey, Integer, String, DateTime

# Allow running this file directly: ensure project root is on path
_project_root = Path(__file__).resolve().parent.parent.parent.parent
if str(_project_root) not in sys.path:
    sys.path.insert(0, str(_project_root))

from src.model.sql_alchemy_model.base import Base



class Appointment(Base):
    __tablename__ = "appointments"
    __table_args__ = {"extend_existing": True}
    appointment_id = Column(Integer, primary_key=True, autoincrement=True)
    patient_id = Column(Integer, ForeignKey("patients.patient_id"))
    appointment_time = Column(DateTime)
    appointment_type = Column(String)
    appointment_status = Column(String, default="pending")
    appointment_notes = Column(String)
    appointment_created_at = Column(DateTime, default=datetime.datetime.now)








if __name__ == "__main__":
    from src.database import get_session

    # print all the appointments
    db = get_session()
    appointments = db.query(Appointment).all()
    for appointment in appointments:
        print(
            f"id={appointment.appointment_id} patient_id={appointment.patient_id} "
            f"time={appointment.appointment_time} type={appointment.appointment_type} "
            f"status={appointment.appointment_status} notes={appointment.appointment_notes} "
            f"created_at={appointment.appointment_created_at}"
        )
    db.close()


