from pydantic import BaseModel
from typing import Optional
from datetime import datetime
from enum import Enum

class UrgencyLevel(str, Enum):
    ROUTINE = "ROUTINE"
    URGENT = "URGENT"
    STAT = "STAT"

class PharmaceuticalNote(BaseModel):
    room_number: str
    medication: str
    dosage: Optional[str] = None
    instructions: Optional[str] = None
    urgency: UrgencyLevel = UrgencyLevel.ROUTINE
    confidence: float
    timestamp: datetime
    call_id: str
    transcription: str
    nurse_phone: Optional[str] = None

class CallSession(BaseModel):
    call_id: str
    start_time: datetime
    end_time: Optional[datetime] = None
    transcription: str = ""
    notes_extracted: list[PharmaceuticalNote] = []