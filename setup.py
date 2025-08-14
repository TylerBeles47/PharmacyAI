#!/usr/bin/env python3
import subprocess
import sys
import os
from pathlib import Path

def run_command(command, description):
    print(f"⏳ {description}...")
    try:
        result = subprocess.run(command, shell=True, check=True, capture_output=True, text=True)
        print(f"✅ {description} completed")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ {description} failed: {e}")
        print(f"Error output: {e.stderr}")
        return False

def setup_pharmaceutical_ai():
    print("🏥 Setting up Pharmaceutical Call AI System...")
    
    if not Path('.env').exists():
        print("📋 Creating environment file from template...")
        subprocess.run("cp .env.example .env", shell=True)
        print("⚠️  Please edit .env file with your actual API keys and phone numbers")
    
    print("📦 Installing Python dependencies...")
    if not run_command("pip install -r requirements.txt", "Installing dependencies"):
        return False
    
    print("🗄️  Initializing database...")
    if not run_command("python3 -c 'from database import db_manager; db_manager.init_database()'", 
                      "Database initialization"):
        return False
    
    print("🧪 Running tests...")
    run_command("python3 -m pytest test_pharmaceutical_ai.py -v", "Running tests")
    
    print("📁 Creating log directory...")
    os.makedirs('logs', exist_ok=True)
    
    print("\n🎉 Setup complete!")
    print("\n📝 Next steps:")
    print("1. Edit .env file with your Twilio and OpenAI credentials")
    print("2. Configure nurse phone numbers in config.py")
    print("3. Run: python main.py to start the system")
    print("4. Test SMS: curl -X POST http://localhost:5000/test/sms -H 'Content-Type: application/json' -d '{\"phone_number\":\"+1234567890\"}'")
    print("5. Check health: curl http://localhost:5000/health")
    
    return True

if __name__ == "__main__":
    if not setup_pharmaceutical_ai():
        sys.exit(1)