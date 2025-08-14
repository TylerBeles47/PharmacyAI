import asyncio
import io
import wave
import base64
from openai import OpenAI
from config import config
import logging

logger = logging.getLogger(__name__)

class TranscriptionService:
    def __init__(self):
        self._client = None
        self.audio_buffers = {}
        self.transcription_callbacks = {}
    
    @property
    def client(self):
        if self._client is None:
            self._client = OpenAI(api_key=config.openai_api_key)
        return self._client
        
    def register_call(self, call_id: str, callback):
        self.audio_buffers[call_id] = []
        self.transcription_callbacks[call_id] = callback
        
    def unregister_call(self, call_id: str):
        if call_id in self.audio_buffers:
            del self.audio_buffers[call_id]
        if call_id in self.transcription_callbacks:
            del self.transcription_callbacks[call_id]
    
    async def add_audio_chunk(self, call_id: str, audio_payload: str):
        if call_id not in self.audio_buffers:
            return
            
        try:
            audio_data = base64.b64decode(audio_payload)
            self.audio_buffers[call_id].append(audio_data)
            
            if len(self.audio_buffers[call_id]) >= 30:
                await self.process_accumulated_audio(call_id)
                
        except Exception as e:
            logger.error(f"Error adding audio chunk: {e}")
    
    async def process_accumulated_audio(self, call_id: str):
        if call_id not in self.audio_buffers or not self.audio_buffers[call_id]:
            return
            
        try:
            combined_audio = b''.join(self.audio_buffers[call_id])
            self.audio_buffers[call_id] = []
            
            audio_file = self.create_wav_file(combined_audio)
            
            transcript = await self.transcribe_audio(audio_file)
            
            if transcript and call_id in self.transcription_callbacks:
                await self.transcription_callbacks[call_id](transcript)
                
        except Exception as e:
            logger.error(f"Error processing accumulated audio: {e}")
    
    def create_wav_file(self, audio_data: bytes) -> io.BytesIO:
        wav_buffer = io.BytesIO()
        
        with wave.open(wav_buffer, 'wb') as wav_file:
            wav_file.setnchannels(1)
            wav_file.setsampwidth(2)
            wav_file.setframerate(8000)
            wav_file.writeframes(audio_data)
        
        wav_buffer.seek(0)
        return wav_buffer
    
    async def transcribe_audio(self, audio_file: io.BytesIO) -> str:
        try:
            audio_file.name = "audio.wav"
            
            response = self.client.audio.transcriptions.create(
                model="whisper-1",
                file=audio_file,
                response_format="text"
            )
            
            return response.strip() if response else ""
            
        except Exception as e:
            logger.error(f"Error transcribing audio: {e}")
            return ""
    
    async def finalize_call_transcription(self, call_id: str):
        if call_id in self.audio_buffers and self.audio_buffers[call_id]:
            await self.process_accumulated_audio(call_id)
        
        self.unregister_call(call_id)

transcription_service = TranscriptionService()