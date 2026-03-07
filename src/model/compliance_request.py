import datetime
from typing import Optional
from pydantic import BaseModel

from src.model.recording import Recording
from ai.client_factory import get_client
import os
from dotenv import load_dotenv
load_dotenv()

MODEL_NAME = os.getenv("MODEL_NAME")

class ComplianceRequest(BaseModel):
    proposed_time: Optional[datetime.datetime] = None 
    patient_timezone: Optional[str] = None
    consent_to_call: bool
    phone_number: str
    number_of_attempts: int = 0

