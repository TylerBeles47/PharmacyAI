import logging
import logging.handlers
from datetime import datetime
import os

def setup_logging():
    log_directory = "logs"
    if not os.path.exists(log_directory):
        os.makedirs(log_directory)
    
    log_filename = f"{log_directory}/pharmaceutical_ai_{datetime.now().strftime('%Y%m%d')}.log"
    
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.handlers.RotatingFileHandler(
                log_filename,
                maxBytes=10*1024*1024,
                backupCount=5
            ),
            logging.StreamHandler()
        ]
    )
    
    logging.getLogger("twilio").setLevel(logging.WARNING)
    logging.getLogger("openai").setLevel(logging.WARNING)
    logging.getLogger("websockets").setLevel(logging.WARNING)

def log_pharmaceutical_extraction(call_id: str, notes_count: int, transcription_length: int):
    logger = logging.getLogger(__name__)
    logger.info(f"Call {call_id}: Extracted {notes_count} pharmaceutical notes from {transcription_length} char transcription")

def log_sms_notification(note, success: bool):
    logger = logging.getLogger(__name__)
    if success:
        logger.info(f"SMS sent for Room {note.room_number}: {note.medication}")
    else:
        logger.error(f"Failed to send SMS for Room {note.room_number}: {note.medication}")

def log_call_monitoring(call_id: str, action: str, details: str = ""):
    logger = logging.getLogger(__name__)
    logger.info(f"Call {call_id} - {action}: {details}")

def log_system_health(component: str, status: str, details: str = ""):
    logger = logging.getLogger(__name__)
    if status == "healthy":
        logger.info(f"System Health - {component}: {status} {details}")
    else:
        logger.warning(f"System Health - {component}: {status} {details}")