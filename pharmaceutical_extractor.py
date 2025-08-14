import json
import re
from datetime import datetime
from openai import OpenAI
from models import PharmaceuticalNote, UrgencyLevel
from config import config
import logging

logger = logging.getLogger(__name__)

class PharmaceuticalExtractor:
    def __init__(self):
        self._client = None
    
    @property
    def client(self):
        if self._client is None:
            self._client = OpenAI(api_key=config.openai_api_key)
        return self._client
        
    async def extract_pharmaceutical_info(self, transcription: str, call_id: str) -> list[PharmaceuticalNote]:
        try:
            extraction_prompt = self._create_extraction_prompt(transcription)
            
            response = self.client.chat.completions.create(
                model="gpt-4",
                messages=[
                    {"role": "system", "content": self._get_system_prompt()},
                    {"role": "user", "content": extraction_prompt}
                ],
                temperature=0.1,
                max_tokens=1500
            )
            
            extracted_data = self._parse_extraction_response(response.choices[0].message.content)
            
            notes = []
            for item in extracted_data:
                if self._validate_extraction(item):
                    note = PharmaceuticalNote(
                        call_id=call_id,
                        room_number=self._normalize_room_number(item['room_number']),
                        medication=item['medication'],
                        dosage=item.get('dosage'),
                        instructions=item.get('instructions'),
                        urgency=UrgencyLevel(item.get('urgency', 'ROUTINE')),
                        confidence=item['confidence'],
                        timestamp=datetime.now(),
                        transcription=transcription,
                        nurse_phone=self._get_nurse_for_room(item['room_number'])
                    )
                    notes.append(note)
            
            return notes
            
        except Exception as e:
            logger.error(f"Error extracting pharmaceutical info: {e}")
            return []
    
    def _get_system_prompt(self) -> str:
        return """You are a specialized AI assistant that extracts pharmaceutical information from hospital phone call transcriptions. 

Your task is to identify and extract:
1. Room numbers (e.g., "Room 205", "205", "two oh five")
2. Medication names (generic and brand names)
3. Dosages (mg, ml, tablets, etc.)
4. Administration instructions (frequency, timing, route)
5. Urgency level (ROUTINE, URGENT, STAT)

Provide a confidence score (0.0-1.0) for each extraction based on how clearly the information was stated.

Only extract information when you are reasonably confident it refers to actual medication needs.

Respond in valid JSON format with an array of objects."""
    
    def _create_extraction_prompt(self, transcription: str) -> str:
        return f"""Analyze this hospital phone call transcription and extract pharmaceutical information:

"{transcription}"

Extract any mentions of:
- Room numbers and medication needs
- Specific medications with dosages
- Administration instructions
- Urgency indicators

Format your response as a JSON array of objects with these fields:
- room_number: string (normalized, e.g., "205")
- medication: string (medication name)
- dosage: string or null (e.g., "500mg", "2 tablets")
- instructions: string or null (e.g., "every 6 hours", "as needed")
- urgency: string ("ROUTINE", "URGENT", or "STAT")
- confidence: number (0.0-1.0)

Only include items where you are at least 50% confident about the room number and medication."""
    
    def _parse_extraction_response(self, response_text: str) -> list:
        try:
            cleaned_response = self._clean_json_response(response_text)
            return json.loads(cleaned_response)
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse JSON response: {e}")
            return []
    
    def _clean_json_response(self, response_text: str) -> str:
        response_text = response_text.strip()
        
        if response_text.startswith('```json'):
            response_text = response_text[7:]
        if response_text.endswith('```'):
            response_text = response_text[:-3]
            
        return response_text.strip()
    
    def _validate_extraction(self, item: dict) -> bool:
        required_fields = ['room_number', 'medication', 'confidence']
        
        if not all(field in item for field in required_fields):
            return False
            
        if item['confidence'] < config.confidence_threshold:
            return False
            
        if not self._is_valid_room_number(item['room_number']):
            return False
            
        if not item['medication'] or len(item['medication'].strip()) < 2:
            return False
            
        return True
    
    def _is_valid_room_number(self, room_str: str) -> bool:
        if not room_str:
            return False
            
        normalized = self._normalize_room_number(room_str)
        
        return bool(re.match(r'^\d{3}[A-Z]?$', normalized))
    
    def _normalize_room_number(self, room_str: str) -> str:
        room_str = str(room_str).strip().upper()
        
        room_str = re.sub(r'^ROOM\s+', '', room_str)
        
        number_words = {
            'ZERO': '0', 'ONE': '1', 'TWO': '2', 'THREE': '3', 'FOUR': '4',
            'FIVE': '5', 'SIX': '6', 'SEVEN': '7', 'EIGHT': '8', 'NINE': '9',
            'OH': '0'
        }
        
        for word, digit in number_words.items():
            room_str = room_str.replace(word, digit)
        
        match = re.search(r'(\d{3}[A-Z]?)', room_str)
        if match:
            return match.group(1)
            
        return room_str
    
    def _get_nurse_for_room(self, room_number: str) -> str:
        room_num = int(re.sub(r'[A-Z]', '', str(room_number)))
        
        for room_range, phone in config.nurse_assignments.items():
            start, end = map(int, room_range.split('-'))
            if start <= room_num <= end:
                return phone
                
        return None

pharmaceutical_extractor = PharmaceuticalExtractor()