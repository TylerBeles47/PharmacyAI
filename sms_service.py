from twilio.rest import Client
from models import PharmaceuticalNote
from config import config
import logging

logger = logging.getLogger(__name__)

class SMSService:
    def __init__(self):
        self._client = None
    
    @property
    def client(self):
        if self._client is None:
            self._client = Client(config.twilio_account_sid, config.twilio_auth_token)
        return self._client
        
    async def send_pharmaceutical_notification(self, note: PharmaceuticalNote) -> bool:
        if not note.nurse_phone:
            logger.warning(f"No nurse phone number for room {note.room_number}")
            return False
            
        try:
            message_body = self._format_pharmaceutical_message(note)
            
            message = self.client.messages.create(
                body=message_body,
                from_=config.twilio_phone_number,
                to=note.nurse_phone
            )
            
            logger.info(f"SMS sent to {note.nurse_phone} for room {note.room_number}: {message.sid}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to send SMS: {e}")
            return False
    
    def _format_pharmaceutical_message(self, note: PharmaceuticalNote) -> str:
        urgency_emoji = {
            "ROUTINE": "💊",
            "URGENT": "⚡",
            "STAT": "🚨"
        }
        
        emoji = urgency_emoji.get(note.urgency.value, "💊")
        
        message_parts = [
            f"{emoji} PHARMACY NOTE",
            f"Room: {note.room_number}",
            f"Medication: {note.medication}"
        ]
        
        if note.dosage:
            message_parts.append(f"Dosage: {note.dosage}")
            
        if note.instructions:
            message_parts.append(f"Instructions: {note.instructions}")
            
        message_parts.append(f"Urgency: {note.urgency.value}")
        
        confidence_percentage = int(note.confidence * 100)
        message_parts.append(f"Confidence: {confidence_percentage}%")
        
        message_parts.append(f"Time: {note.timestamp.strftime('%H:%M')}")
        
        return "\n".join(message_parts)
    
    async def send_test_message(self, phone_number: str) -> bool:
        try:
            message = self.client.messages.create(
                body="🏥 Pharmaceutical AI System - Test Message\nSystem is operational and ready to monitor calls.",
                from_=config.twilio_phone_number,
                to=phone_number
            )
            
            logger.info(f"Test SMS sent to {phone_number}: {message.sid}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to send test SMS: {e}")
            return False

sms_service = SMSService()