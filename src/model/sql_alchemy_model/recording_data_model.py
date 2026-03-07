from sqlalchemy import Column, Integer, String, DateTime, JSON
from .base import Base
import json


class Recording(Base):
    __tablename__ = "recordings"
    id = Column(Integer, primary_key=True, autoincrement=True)
    patient_id = Column(String)
    last_call_time = Column(DateTime)
    json_blob = Column(JSON)

    def to_json(self):
        return json.dumps({
            "id": self.id,
            "patient_id": self.patient_id,
            "last_call_time": self.last_call_time.isoformat() if self.last_call_time else None,
            "json_blob": self.json_blob,
        }, default=str)