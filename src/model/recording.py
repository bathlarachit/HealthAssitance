import datetime
import sys
from pathlib import Path

# Ensure project root is on path when running as script or module
_root = Path(__file__).resolve().parents[2]
if str(_root) not in sys.path:
    sys.path.insert(0, str(_root))

from pydantic import BaseModel, Field, model_validator
from typing import List, Optional

from src.parser.json_parser import read_json_file
from src.model.conversation import Conversation


def _parse_utc_datetime(value: str) -> datetime.datetime:
    """Parse ISO 8601 datetime string (e.g. 2026-03-05T14:30:00Z) to timezone-aware UTC datetime."""
    normalized = value.replace("Z", "+00:00")
    return datetime.datetime.fromisoformat(normalized)


class Recording(BaseModel):
    call_id: str = Field(alias="callId")
    patient_phone: str = Field(alias="patientPhone")
    patient_timezone: str = Field(alias="patientTimezone")
    call_time: str = Field(alias="callTime")
    call_type: str = Field(alias="callType")
    conversation: List[Conversation]
    time_in_utc: Optional[datetime.datetime] = Field(default=None, alias="timeInUTC")

    @model_validator(mode="before")
    @classmethod
    def set_time_in_utc_from_call_time(cls, data: dict) -> dict:
        if isinstance(data, dict) and data.get("timeInUTC") is None and data.get("callTime"):
            data = {**data, "timeInUTC": _parse_utc_datetime(data["callTime"])}
        return data

    @classmethod
    def from_json(cls, json_data: dict) -> "Recording":
        return cls.model_validate(json_data)




if __name__ == "__main__":
    json_data = read_json_file("recording.json")
    recording = Recording.from_json(json_data)
    print(recording)