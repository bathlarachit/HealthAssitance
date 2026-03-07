from dataclasses import dataclass
from typing import Literal
from pydantic import BaseModel


class Conversation(BaseModel):
    speaker: Literal["agent", "patient"]
    text: str
