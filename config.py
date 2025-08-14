import os
from dotenv import load_dotenv
from pydantic import BaseModel
from typing import Dict

load_dotenv()

class Config(BaseModel):
    twilio_account_sid: str = os.getenv("TWILIO_ACCOUNT_SID", "")
    twilio_auth_token: str = os.getenv("TWILIO_AUTH_TOKEN", "")
    twilio_phone_number: str = os.getenv("TWILIO_PHONE_NUMBER", "")
    openai_api_key: str = os.getenv("OPENAI_API_KEY", "")
    database_path: str = os.getenv("DATABASE_PATH", "./pharmaceutical_ai.db")
    confidence_threshold: float = 0.7
    
    nurse_assignments: Dict[str, str] = {
        "201-210": "+1234567890",
        "211-220": "+1234567891",
        "221-230": "+1234567892"
    }

config = Config()