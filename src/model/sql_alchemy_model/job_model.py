from sqlalchemy import Column, ForeignKey, Integer, String, DateTime
from .base import Base
import json


class Job(Base):
    __tablename__ = "jobs"
    job_id = Column(Integer, primary_key=True, autoincrement=True)
    patient_id = Column(Integer, ForeignKey("patients.patient_id"))
    proposed_time = Column(DateTime)
    status = Column(String)

    def to_json(self):
        return json.dumps({
            "job_id": self.job_id,
            "patient_id": self.patient_id,
            "proposed_time": self.proposed_time.isoformat() if self.proposed_time else None,
            "status": self.status,
        }, default=str)
