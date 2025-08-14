import asyncio
import logging
from datetime import datetime
from flask import Flask, request
from twilio_integration import twilio_handler, TwilioWebSocketServer
from transcription import transcription_service
from pharmaceutical_extractor import pharmaceutical_extractor
from sms_service import sms_service
from database import db_manager
from logging_config import setup_logging, log_pharmaceutical_extraction, log_sms_notification, log_call_monitoring

setup_logging()
logger = logging.getLogger(__name__)

app = Flask(__name__)

class PharmaceuticalAI:
    def __init__(self):
        self.active_calls = {}
        
    async def handle_transcription(self, call_id: str, transcription: str):
        try:
            logger.info(f"Processing transcription for call {call_id}: {len(transcription)} characters")
            
            notes = await pharmaceutical_extractor.extract_pharmaceutical_info(transcription, call_id)
            
            log_pharmaceutical_extraction(call_id, len(notes), len(transcription))
            
            for note in notes:
                success = await self.process_pharmaceutical_note(note)
                log_sms_notification(note, success)
                
        except Exception as e:
            logger.error(f"Error handling transcription for call {call_id}: {e}")
    
    async def process_pharmaceutical_note(self, note) -> bool:
        try:
            db_success = db_manager.save_pharmaceutical_note(note)
            if not db_success:
                logger.error(f"Failed to save note to database: Room {note.room_number}")
                
            sms_success = await sms_service.send_pharmaceutical_notification(note)
            
            return sms_success
            
        except Exception as e:
            logger.error(f"Error processing pharmaceutical note: {e}")
            return False
    
    async def start_call_monitoring(self, call_sid: str):
        try:
            transcription_service.register_call(
                call_sid, 
                lambda transcript: self.handle_transcription(call_sid, transcript)
            )
            
            session = await twilio_handler.handle_incoming_call(call_sid, "", "")
            self.active_calls[call_sid] = session
            
            log_call_monitoring(call_sid, "started", "Monitoring initiated")
            
        except Exception as e:
            logger.error(f"Error starting call monitoring: {e}")
    
    async def end_call_monitoring(self, call_sid: str):
        try:
            await transcription_service.finalize_call_transcription(call_sid)
            await twilio_handler.end_call_monitoring(call_sid)
            
            if call_sid in self.active_calls:
                del self.active_calls[call_sid]
            
            log_call_monitoring(call_sid, "ended", "Monitoring completed")
            
        except Exception as e:
            logger.error(f"Error ending call monitoring: {e}")

pharmaceutical_ai = PharmaceuticalAI()

@app.route("/webhook/call", methods=['POST'])
def handle_call_webhook():
    try:
        call_sid = request.values.get('CallSid')
        call_status = request.values.get('CallStatus')
        
        logger.info(f"Call webhook: {call_sid} - {call_status}")
        
        if call_status == 'in-progress':
            asyncio.create_task(pharmaceutical_ai.start_call_monitoring(call_sid))
        elif call_status in ['completed', 'busy', 'failed', 'no-answer']:
            asyncio.create_task(pharmaceutical_ai.end_call_monitoring(call_sid))
        
        websocket_url = f"wss://your-domain.com/media-stream"
        twiml_response = twilio_handler.create_twiml_response(websocket_url)
        
        return twiml_response, 200, {'Content-Type': 'text/xml'}
        
    except Exception as e:
        logger.error(f"Error in call webhook: {e}")
        return str(e), 500

@app.route("/health", methods=['GET'])
def health_check():
    try:
        db_test = db_manager.init_database()
        
        return {
            "status": "healthy",
            "timestamp": datetime.now().isoformat(),
            "components": {
                "database": "healthy",
                "transcription": "healthy",
                "extraction": "healthy",
                "sms": "healthy"
            }
        }, 200
        
    except Exception as e:
        logger.error(f"Health check failed: {e}")
        return {"status": "unhealthy", "error": str(e)}, 500

@app.route("/test/sms", methods=['POST'])
def test_sms():
    try:
        phone_number = request.json.get('phone_number')
        if not phone_number:
            return {"error": "phone_number required"}, 400
            
        success = asyncio.run(sms_service.send_test_message(phone_number))
        
        if success:
            return {"message": "Test SMS sent successfully"}, 200
        else:
            return {"error": "Failed to send test SMS"}, 500
            
    except Exception as e:
        logger.error(f"Error in test SMS: {e}")
        return {"error": str(e)}, 500

@app.route("/test/conference", methods=['POST'])
def create_test_conference():
    try:
        data = request.json
        phone1 = data.get('phone1')  # Hospital staff
        phone2 = data.get('phone2')  # Patient/family
        
        if not phone1 or not phone2:
            return {"error": "phone1 and phone2 required"}, 400
        
        conference_name = f"pharma_test_{int(datetime.now().timestamp())}"
        
        # Call both parties and add to conference
        client = twilio_handler.client
        
        call1 = client.calls.create(
            twiml=f'''<Response>
                <Say>You are being connected to a monitored pharmaceutical call.</Say>
                <Dial>
                    <Conference startConferenceOnEnter="true" endConferenceOnExit="true">
                        {conference_name}
                    </Conference>
                </Dial>
            </Response>''',
            to=phone1,
            from_=config.twilio_phone_number
        )
        
        call2 = client.calls.create(
            twiml=f'''<Response>
                <Say>You are being connected to a monitored pharmaceutical call.</Say>
                <Dial>
                    <Conference startConferenceOnEnter="true">
                        {conference_name}
                    </Conference>
                </Dial>
            </Response>''',
            to=phone2,
            from_=config.twilio_phone_number
        )
        
        return {
            "message": "Conference created successfully",
            "conference_name": conference_name,
            "call1_sid": call1.sid,
            "call2_sid": call2.sid
        }, 200
        
    except Exception as e:
        logger.error(f"Error creating test conference: {e}")
        return {"error": str(e)}, 500

async def start_websocket_server():
    server = TwilioWebSocketServer()
    await server.start_server()

def run_flask_app():
    app.run(host='0.0.0.0', port=5000)

if __name__ == "__main__":
    logger.info("Starting Pharmaceutical Call AI System...")
    
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    
    try:
        import threading
        
        flask_thread = threading.Thread(target=run_flask_app, daemon=True)
        flask_thread.start()
        
        loop.run_until_complete(start_websocket_server())
        
    except KeyboardInterrupt:
        logger.info("Shutting down Pharmaceutical Call AI System...")
    except Exception as e:
        logger.error(f"Fatal error: {e}")
    finally:
        loop.close()