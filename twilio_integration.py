import asyncio
import websockets
import json
import base64
from datetime import datetime
from twilio.rest import Client
from twilio.twiml.voice_response import VoiceResponse
from config import config
from models import CallSession
from database import db_manager
import logging

logger = logging.getLogger(__name__)

class TwilioCallHandler:
    def __init__(self):
        self.client = Client(config.twilio_account_sid, config.twilio_auth_token)
        self.active_calls = {}
        
    async def handle_incoming_call(self, call_sid: str, from_number: str, to_number: str):
        session = CallSession(
            call_id=call_sid,
            start_time=datetime.now()
        )
        
        self.active_calls[call_sid] = session
        db_manager.create_call_session(session)
        
        logger.info(f"Started monitoring call {call_sid}")
        return session
    
    def create_twiml_response(self, websocket_url: str) -> str:
        response = VoiceResponse()
        
        response.say("This call is being monitored for pharmaceutical information extraction.")
        
        start = response.start()
        start.stream(url=websocket_url)
        
        response.pause(length=3600)
        
        return str(response)
    
    async def handle_media_stream(self, websocket, path):
        call_sid = None
        
        try:
            async for message in websocket:
                data = json.loads(message)
                
                if data['event'] == 'start':
                    call_sid = data['start']['callSid']
                    logger.info(f"Media stream started for call {call_sid}")
                    
                elif data['event'] == 'media':
                    if call_sid and call_sid in self.active_calls:
                        audio_payload = data['media']['payload']
                        await self.process_audio_chunk(call_sid, audio_payload)
                        
                elif data['event'] == 'stop':
                    if call_sid:
                        await self.end_call_monitoring(call_sid)
                        
        except websockets.exceptions.ConnectionClosed:
            if call_sid:
                await self.end_call_monitoring(call_sid)
        except Exception as e:
            logger.error(f"Error handling media stream: {e}")
    
    async def process_audio_chunk(self, call_sid: str, audio_payload: str):
        if call_sid not in self.active_calls:
            return
            
        try:
            audio_data = base64.b64decode(audio_payload)
            
        except Exception as e:
            logger.error(f"Error processing audio chunk: {e}")
    
    async def end_call_monitoring(self, call_sid: str):
        if call_sid in self.active_calls:
            session = self.active_calls[call_sid]
            session.end_time = datetime.now()
            
            del self.active_calls[call_sid]
            logger.info(f"Ended monitoring for call {call_sid}")

class TwilioWebSocketServer:
    def __init__(self, host='localhost', port=8080):
        self.host = host
        self.port = port
        self.handler = TwilioCallHandler()
    
    async def start_server(self):
        logger.info(f"Starting WebSocket server on {self.host}:{self.port}")
        
        async with websockets.serve(
            self.handler.handle_media_stream,
            self.host,
            self.port
        ):
            await asyncio.Future()

twilio_handler = TwilioCallHandler()