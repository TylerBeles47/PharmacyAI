# HealthAI - Pharmaceutical Call Monitoring System

🏥 **Work in Progress** - An AI-powered system for monitoring pharmaceutical conversations and automatically extracting medication information from healthcare calls.

## Overview

HealthAI is an intelligent call monitoring system designed for healthcare environments. It listens to phone conversations, transcribes them in real-time, and uses AI to extract pharmaceutical information such as medication requests, dosages, and patient details. The system automatically notifies assigned nurses via SMS when pharmaceutical interventions are needed.

## Features

- **Real-time Call Monitoring**: Integrates with Twilio for live call transcription
- **AI-Powered Extraction**: Uses OpenAI GPT-4 to identify pharmaceutical information from conversations
- **Smart SMS Notifications**: Automatically alerts assigned nurses based on room numbers
- **Database Logging**: Stores all pharmaceutical notes and call data
- **Health Monitoring**: Built-in health checks and comprehensive logging
- **Conference Call Support**: Handles multi-party pharmaceutical consultations

## Technology Stack

- **Backend**: Python, Flask
- **AI/ML**: OpenAI GPT-4, Whisper for transcription
- **Communication**: Twilio for voice/SMS integration
- **Database**: SQLite with custom ORM
- **Real-time**: WebSocket connections for live audio streaming
- **Testing**: pytest with async support

## Project Structure

```
healthAI/
├── main.py                    # Main application entry point
├── pharmaceutical_extractor.py # AI extraction logic
├── transcription.py           # Audio transcription service
├── twilio_integration.py      # Twilio API integration
├── sms_service.py            # SMS notification system
├── database.py               # Database management
├── models.py                 # Data models and schemas
├── config.py                 # Configuration management
├── logging_config.py         # Logging setup
├── setup.py                  # Installation script
├── requirements.txt          # Python dependencies
├── test_pharmaceutical_ai.py # Test suite
└── logs/                     # Application logs
```

## Installation

1. **Clone the repository**
   ```bash
   git clone <your-repo-url>
   cd healthAI
   ```

2. **Run the setup script**
   ```bash
   python setup.py
   ```

3. **Configure environment variables**
   ```bash
   # Edit .env file with your credentials
   TWILIO_ACCOUNT_SID=your_twilio_sid
   TWILIO_AUTH_TOKEN=your_twilio_token
   TWILIO_PHONE_NUMBER=your_twilio_phone
   OPENAI_API_KEY=your_openai_key
   DATABASE_PATH=./pharmaceutical_ai.db
   ```

4. **Update nurse assignments**
   Edit `config.py` to configure room-to-nurse phone number mappings:
   ```python
   nurse_assignments: Dict[str, str] = {
       "201-210": "+1234567890",  # Nurse for rooms 201-210
       "211-220": "+1234567891",  # Nurse for rooms 211-220
       # Add more assignments...
   }
   ```

## Usage

### Starting the System

```bash
python main.py
```

This starts both the Flask web server (port 5000) and WebSocket server for real-time audio processing.

### API Endpoints

- **Health Check**: `GET /health`
- **Call Webhook**: `POST /webhook/call` (for Twilio integration)
- **Test SMS**: `POST /test/sms`
- **Test Conference**: `POST /test/conference`

### Testing

```bash
# Run all tests
python -m pytest test_pharmaceutical_ai.py -v

# Test SMS functionality
curl -X POST http://localhost:5000/test/sms \
  -H 'Content-Type: application/json' \
  -d '{"phone_number":"+1234567890"}'

# Check system health
curl http://localhost:5000/health
```

## How It Works

1. **Call Monitoring**: Twilio forwards incoming calls to the system
2. **Real-time Transcription**: Audio is transcribed using Whisper
3. **AI Analysis**: GPT-4 analyzes transcripts for pharmaceutical information
4. **Data Extraction**: System identifies medications, dosages, room numbers, urgency levels
5. **Nurse Notification**: SMS alerts are sent to assigned nurses
6. **Database Storage**: All interactions are logged for compliance and review

## Development Status

🚧 **This project is currently in development**

### Completed Features
- ✅ Basic call monitoring infrastructure
- ✅ AI-powered pharmaceutical extraction
- ✅ SMS notification system
- ✅ Database schema and management
- ✅ Health monitoring and logging
- ✅ Test suite framework

### In Progress
- 🔄 Enhanced error handling and recovery
- 🔄 Advanced pharmaceutical detection algorithms
- 🔄 User interface for monitoring and configuration
- 🔄 Integration testing with real Twilio workflows

### Planned Features
- 📋 Web dashboard for call monitoring
- 📋 Advanced analytics and reporting
- 📋 Multi-language support
- 📋 Integration with hospital management systems
- 📋 Enhanced security and HIPAA compliance features

## Requirements

- Python 3.8+
- Twilio account with phone number
- OpenAI API access
- SSL certificate (for production webhook endpoints)

## Contributing

This project is in active development. Please feel free to:

1. Report bugs and issues
2. Suggest new features
3. Submit pull requests
4. Improve documentation

## Security & Compliance

⚠️ **Important**: This system handles sensitive healthcare data. Ensure proper security measures are implemented before production use:

- Enable HTTPS for all endpoints
- Implement proper authentication
- Follow HIPAA compliance guidelines
- Regular security audits
- Encrypted data storage

## License

[Add your license information here]

## Contact

[Add your contact information here]

---

**Note**: This is a work-in-progress project. Use in production environments only after thorough testing and security review.