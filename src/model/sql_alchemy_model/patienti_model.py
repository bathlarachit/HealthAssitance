from sqlalchemy import Column, Integer, String
from .base import Base



class Patient(Base):
    __tablename__ = "patients"

    patient_id = Column(Integer, primary_key=True, autoincrement=True)
    patient_name = Column(String)
    patient_number = Column(String) 

