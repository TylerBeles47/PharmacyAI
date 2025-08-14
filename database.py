import sqlite3
import json
from datetime import datetime
from typing import List, Optional
from models import PharmaceuticalNote, CallSession
from config import config

class DatabaseManager:
    def __init__(self, db_path: str = None):
        self.db_path = db_path or config.database_path
        self.init_database()
    
    def init_database(self):
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS call_sessions (
                    id TEXT PRIMARY KEY,
                    start_time TEXT NOT NULL,
                    end_time TEXT,
                    transcription TEXT DEFAULT ''
                )
            ''')
            
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS pharmaceutical_notes (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    call_id TEXT NOT NULL,
                    room_number TEXT NOT NULL,
                    medication TEXT NOT NULL,
                    dosage TEXT,
                    instructions TEXT,
                    urgency TEXT NOT NULL,
                    confidence REAL NOT NULL,
                    timestamp TEXT NOT NULL,
                    transcription TEXT NOT NULL,
                    nurse_phone TEXT,
                    FOREIGN KEY (call_id) REFERENCES call_sessions (id)
                )
            ''')
            
            conn.commit()
    
    def create_call_session(self, session: CallSession) -> bool:
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    INSERT INTO call_sessions (id, start_time, end_time, transcription)
                    VALUES (?, ?, ?, ?)
                ''', (session.call_id, session.start_time.isoformat(), 
                      session.end_time.isoformat() if session.end_time else None,
                      session.transcription))
                conn.commit()
                return True
        except sqlite3.Error:
            return False
    
    def save_pharmaceutical_note(self, note: PharmaceuticalNote) -> bool:
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    INSERT INTO pharmaceutical_notes 
                    (call_id, room_number, medication, dosage, instructions, 
                     urgency, confidence, timestamp, transcription, nurse_phone)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', (note.call_id, note.room_number, note.medication, 
                      note.dosage, note.instructions, note.urgency.value,
                      note.confidence, note.timestamp.isoformat(),
                      note.transcription, note.nurse_phone))
                conn.commit()
                return True
        except sqlite3.Error:
            return False
    
    def get_notes_by_call(self, call_id: str) -> List[PharmaceuticalNote]:
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT * FROM pharmaceutical_notes WHERE call_id = ?
            ''', (call_id,))
            
            rows = cursor.fetchall()
            notes = []
            for row in rows:
                note = PharmaceuticalNote(
                    call_id=row[1],
                    room_number=row[2],
                    medication=row[3],
                    dosage=row[4],
                    instructions=row[5],
                    urgency=row[6],
                    confidence=row[7],
                    timestamp=datetime.fromisoformat(row[8]),
                    transcription=row[9],
                    nurse_phone=row[10]
                )
                notes.append(note)
            return notes

db_manager = DatabaseManager()