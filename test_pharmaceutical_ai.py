import pytest
import asyncio
from datetime import datetime
from models import PharmaceuticalNote, UrgencyLevel
from pharmaceutical_extractor import pharmaceutical_extractor
from sms_service import sms_service
from database import DatabaseManager
import tempfile
import os

class TestPharmaceuticalExtractor:
    def test_room_number_normalization(self):
        extractor = pharmaceutical_extractor
        
        assert extractor._normalize_room_number("Room 205") == "205"
        assert extractor._normalize_room_number("two oh five") == "205"
        assert extractor._normalize_room_number("205A") == "205A"
        assert extractor._normalize_room_number("room two zero five") == "205"
    
    def test_room_validation(self):
        extractor = pharmaceutical_extractor
        
        assert extractor._is_valid_room_number("205")
        assert extractor._is_valid_room_number("205A")
        assert not extractor._is_valid_room_number("25")
        assert not extractor._is_valid_room_number("invalid")
    
    @pytest.mark.asyncio
    async def test_extraction_validation(self):
        extractor = pharmaceutical_extractor
        
        valid_item = {
            'room_number': '205',
            'medication': 'Tylenol',
            'confidence': 0.8
        }
        assert extractor._validate_extraction(valid_item)
        
        invalid_confidence = {
            'room_number': '205',
            'medication': 'Tylenol',
            'confidence': 0.5
        }
        assert not extractor._validate_extraction(invalid_confidence)

class TestSMSService:
    def test_message_formatting(self):
        sms = sms_service
        
        note = PharmaceuticalNote(
            call_id="test123",
            room_number="205",
            medication="Tylenol",
            dosage="500mg",
            instructions="every 6 hours",
            urgency=UrgencyLevel.ROUTINE,
            confidence=0.85,
            timestamp=datetime.now(),
            transcription="test transcription"
        )
        
        message = sms._format_pharmaceutical_message(note)
        
        assert "Room: 205" in message
        assert "Medication: Tylenol" in message
        assert "Dosage: 500mg" in message
        assert "Instructions: every 6 hours" in message
        assert "ROUTINE" in message
        assert "85%" in message

class TestDatabase:
    def test_database_operations(self):
        with tempfile.NamedTemporaryFile(suffix='.db', delete=False) as tmp_file:
            test_db_path = tmp_file.name
        
        try:
            db = DatabaseManager(test_db_path)
            
            note = PharmaceuticalNote(
                call_id="test123",
                room_number="205",
                medication="Tylenol",
                dosage="500mg",
                instructions="every 6 hours",
                urgency=UrgencyLevel.ROUTINE,
                confidence=0.85,
                timestamp=datetime.now(),
                transcription="test transcription"
            )
            
            success = db.save_pharmaceutical_note(note)
            assert success
            
            retrieved_notes = db.get_notes_by_call("test123")
            assert len(retrieved_notes) == 1
            assert retrieved_notes[0].room_number == "205"
            assert retrieved_notes[0].medication == "Tylenol"
            
        finally:
            if os.path.exists(test_db_path):
                os.unlink(test_db_path)

class TestIntegration:
    @pytest.mark.asyncio
    async def test_sample_transcription_processing(self):
        sample_transcription = """
        Hello, this is nurse calling about Room 205. 
        The patient needs Tylenol 500mg every 6 hours for pain management.
        This is routine, not urgent.
        """
        
        notes = await pharmaceutical_extractor.extract_pharmaceutical_info(
            sample_transcription, "test_call_123"
        )
        
        assert len(notes) > 0
        note = notes[0]
        assert "205" in note.room_number
        assert "Tylenol" in note.medication or "tylenol" in note.medication.lower()

if __name__ == "__main__":
    pytest.main([__file__, "-v"])