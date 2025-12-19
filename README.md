# Dental Smart Appointment System

An intelligent dental clinic appointment management system powered by AI that provides natural language conversation support for appointment booking, querying, modification, and cancellation.

## Table of Contents

- [Features](#features)
- [System Requirements](#system-requirements)
- [Installation](#installation)
- [Configuration](#configuration)
- [Usage Guide](#usage-guide)
- [Project Structure](#project-structure)
- [Dependencies](#dependencies)
- [Data Management](#data-management)
- [Example Interactions](#example-interactions)
- [Troubleshooting](#troubleshooting)
- [API Reference](#api-reference)
- [Development Guide](#development-guide)
- [License](#license)

## Features

### Core Functionality
- 🤖 **AI-Powered Conversation**: Natural language understanding for appointment management
- 📅 **Smart Appointment Booking**: Collects patient information through conversational interface
- 🔍 **Flexible Query System**: Search appointments by multiple criteria (name, phone, ID)
- ✏️ **Appointment Modification**: Update appointment time or doctor with confirmation
- ❌ **Easy Cancellation**: Remove appointments with verification process
- 🌐 **Multi-language Support**: Handles English and Chinese inputs naturally
- 💾 **Persistent Storage**: CSV-based data storage for reliability

### Advanced Features
- **Intelligent Time Parsing**: Understands various date/time formats (tomorrow 3pm, next Monday 10am, etc.)
- **Conflict Detection**: Automatically checks for scheduling conflicts
- **Alternative Suggestions**: Offers available time slots when requested time is unavailable
- **Batch Operations**: Support for managing multiple appointments
- **Error Recovery**: Graceful handling of user input errors and API failures
- **Formatted Output**: Clean, readable display of appointment information

## System Requirements

### Minimum Requirements
- **Python**: 3.8 or higher
- **Memory**: 512MB RAM minimum
- **Storage**: 100MB free space
- **Network**: Internet connection for OpenAI API access

### Recommended Configuration
- **Python**: 3.9 or 3.10
- **Memory**: 1GB RAM or more
- **Storage**: 500MB free space
- **Network**: Stable internet connection

### External Services
- **OpenAI API**: Valid API key required for AI functionality
- **No database required**: Uses local CSV files for storage

## Installation

### Step 1: Clone or Download
```bash
# Clone from Git repository
git clone <repository-url>
cd DentFlow

# Or download and extract the ZIP file
```

### Step 2: Create Virtual Environment

#### Option A: Using Conda (Recommended)
```bash
# Create new conda environment
conda create -n dentflow_env python=3.9 -y

# Activate the environment
conda activate dentflow_env

# Install dependencies
pip install -r requirements.txt
```

#### Option B: Using venv
```bash
# Create virtual environment
python -m venv dentflow_env

# Windows activation
.\dentflow_env\Scripts\activate

# macOS/Linux activation
source dentflow_env/bin/activate

# Install dependencies
pip install -r requirements.txt
```

#### Option C: Using Docker (Advanced)
```dockerfile
FROM python:3.9-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .

CMD ["python", "main.py"]
```

### Step 3: Environment Configuration
Create a `.env` file in the project root directory:

```env
# OpenAI Configuration
OPENAI_API_KEY=your_openai_api_key_here

# Optional: Custom OpenAI base URL (for enterprise or proxy setups)
# OPENAI_BASE_URL=https://api.openai.com/v1

# Optional: Model selection (default: gpt-3.5-turbo)
# OPENAI_MODEL=gpt-4
```

### Step 4: Verification
```bash
# Test the installation
python -c "import openai, pandas, dateparser; print('All dependencies installed successfully')"

# Run the application
python main.py
```

## Configuration

### Environment Variables
Create `.env` file with the following variables:

| Variable | Required | Description | Default |
|----------|----------|-------------|---------|
| `OPENAI_API_KEY` | Yes | Your OpenAI API key | None |
| `OPENAI_BASE_URL` | No | Custom OpenAI endpoint | https://api.openai.com/v1 |
| `OPENAI_MODEL` | No | OpenAI model to use | gpt-3.5-turbo |

### Schedule Configuration
The system reads doctor schedules from CSV files in the `csv_schedules/` directory. Schedule files should be named: `{doctor_name}_{YYYY-MM}.csv`

#### Schedule File Format:
```csv
Date,Weekday,09:00,10:00,11:00,12:00,13:00,14:00,15:00,16:00
2024-12-18,Wed,,,,,,,,
2024-12-19,Thu,,A121910:John Doe(123-456-7890),,,A121913:Jane Smith(555-234-6789),,
```

## Usage Guide

### Starting the System
```bash
python main.py
```

### Basic Workflow
1. **Launch** the application
2. **Interact** using natural language
3. **Follow prompts** from the AI assistant
4. **Confirm** actions when prompted
5. **Exit** by typing 'exit', 'quit', or 'bye'

### Command Examples

#### Booking Appointments
```
# Simple booking
I want to book tomorrow at 3pm

# Detailed booking in one sentence
Book appointment for Emily Johnson at 555-123-4567 with Dr. Smith for next Monday 2pm

# Step-by-step booking
I'd like to make an appointment
Can I schedule for Friday?
I need 10am please
With Dr. Wilson
Patient: Robert Chen
Phone: 987-654-3210
```

#### Querying Appointments
```
# By name
Check John's appointments
Find all appointments for Mary Johnson

# By phone
Search appointments for 555-123-4567
Query patient with phone 987-654-3210

# By appointment ID
Find appointment A121810
Check details for A121914
```

#### Modifying Appointments
```
# Change time
Change appointment A121810 to tomorrow 10am
Modify my appointment to next Wednesday afternoon
Reschedule for Friday 3pm

# Change doctor
Switch doctor to Dr. Johnson
Change appointment A121814 doctor to Dr. Wilson
```

#### Cancelling Appointments
```
# By reference
Cancel tomorrow's appointment
Remove John's booking
Delete appointment A121810

# Direct cancellation
Cancel A121814
Remove appointment with ID A121915
```

## Project Structure

```
DentFlow/
├── main.py                     # Main application entry point
├── appointment_manager.py      # Core appointment management logic
├── conversation_manager.py     # AI conversation handling
├── llm_client.py              # OpenAI API integration
├── intent_detector.py         # Natural language intent recognition
├── csv_schedule_manager.py    # CSV schedule data management
├── date_parser.py            # Natural language date/time parsing
├── csv_schedules/             # Directory containing doctor schedules
│   ├── Dr__Lee_2024-12.csv   # Individual doctor schedule files
│   ├── Dr__Smith_2024-12.csv
│   └── ...
├── requirements.txt           # Python package dependencies
├── .env                      # Environment configuration file
├── .env.example             # Environment configuration template
└── README.md                # This documentation file
```

## Dependencies

### Core Dependencies
- **openai>=1.30.0**: OpenAI API for AI conversation capabilities
- **python-dotenv>=1.0.0**: Environment variable management
- **pandas>=1.5.0**: Data manipulation and CSV file handling
- **dateparser>=1.1.0**: Natural language date parsing

### Development Dependencies (Optional)
```bash
# For development and testing
pip install pytest pytest-mock black flake8

# For documentation
pip install sphinx
```

## Data Management

### Storage Format
- **Primary Storage**: CSV files in `csv_schedules/` directory
- **File Naming**: `{doctor_name}_{YYYY-MM}.csv`
- **Data Structure**: Daily schedule with time slots as columns

### Appointment Data Format
Each time slot contains appointment data in one of these formats:
```
# Standard format with all information
A121810:John Smith(123-456-7890)

# Legacy format (phone in parentheses)
Jane Doe(555-234-6789)

# Minimal format (name only)
Bob Wilson
```

### Data Backup
```bash
# Backup schedules directory
cp -r csv_schedules/ backup_schedules_$(date +%Y%m%d)/

# Backup individual files
cp csv_schedules/*.csv backup/
```

## Example Interactions

### Complete Booking Session
```
Welcome to Dental Smart Appointment System
==================================================
Hello! I'm your dental appointment assistant
I can help you book, query, modify, or cancel dental services
Please tell me directly what you need help with, for example:
  - "I want to book tomorrow at 3pm"
  - "Check my appointment information"
  - "I want to change my appointment to day after tomorrow morning"
  - "Cancel tomorrow's appointment"
  - "exit" or "bye" to end the conversation

[INFO] Booking requires: patient name, contact phone, appointment time, doctor name
==================================================

You: I'd like to book an appointment

Appointment Booking Mode
==================================================
Assistant: Hello! I'd be happy to help you book a dental appointment.
I need to collect some information to complete your booking:
- Patient name
- Contact phone number
- Appointment time
- Doctor name

Could you please tell me your name?

You: Sarah Johnson

Assistant: Thank you, Sarah. What's your contact phone number?

You: 555-123-4567

Assistant: Got it. When would you like to schedule your appointment?

You: Tomorrow at 2pm

Assistant: And which doctor would you prefer to see?

You: Dr. Lee

Appointment Booking Mode
==================================================
[Complete] Information collection finished!

Assistant: I have your appointment details:
- Name: Sarah Johnson
- Phone: 555-123-4567
- Time: 2024-12-18 14:00
- Doctor: Lee
Please confirm the above information is correct? (y/n): y

[Checking] Checking doctor availability...
✅ Appointment booked successfully!
Your appointment ID is: A121814
Please arrive at the clinic on time. Contact us if you need any changes.

Would you like to book an appointment for someone else?
==================================================
Would you like to book an appointment for someone else?
==================================================

Please enter your choice (yes/no): no

Assistant: Returning to main menu.

Welcome to Dental Smart Appointment System
==================================================
Hello! I'm your dental appointment assistant
...
```

### Query Session
```
You: Check Sarah's appointment

Assistant: Found 1 appointment record for Name for 'Sarah':
--------------------------------------------------
Appointment ID: A121814
Doctor: Lee
Time: 2024-12-18 14:00
Name: Sarah Johnson
Phone: 555-123-4567
--------------------------------------------------

Would you like to make another query?
==================================================
Would you like to make another query?
==================================================

Please enter your choice (yes/no): no

Assistant: Returning to main menu.
```

### Modification Session
```
You: Change appointment A121814 to tomorrow 10am

Appointment modification mode
==================================================
Assistant: Current appointment information:
Appointment ID: A121814
Doctor: Lee
Time: 2024-12-18 14:00
Name: Sarah Johnson
Phone: 555-123-4567
--------------------------------------------------

Assistant: Please tell me what you want to modify?
- You can say: 'change time to tomorrow 3pm'
- You can say: 'change doctor to Dr. Wang'
- You can say: 'return' or 'exit'

You: change time to tomorrow 10am

✅ Appointment modified successfully! New appointment time: 2024-12-19 10:00, Doctor: Lee

Updated Appointment Details
==================================================
Updated Appointment Details
==================================================
Appointment ID: A121814
Doctor: Lee
Time: 2024-12-19 10:00
Name: Sarah Johnson
Phone: 555-123-4567
==================================================

Would you like to make another modification?
==================================================
Would you like to make another modification?
==================================================

Please enter your choice (yes/no): no

Assistant: Returning to main menu.
```

### Cancellation Session
```
You: Cancel Sarah's appointment

Appointment cancellation mode
==================================================
Assistant: Please tell me which appointment you want to cancel. You can find it by:
- Name (e.g., cancel John's appointment)
- Phone (e.g., cancel appointment for 138****1234)
- Appointment ID (e.g., cancel A121510)

You: cancel A121814

Assistant: Are you sure you want to cancel the following appointment?
Appointment ID: A121814
Doctor: Lee
Time: 2024-12-19 10:00
Name: Sarah Johnson

Confirm cancellation? (y/n): y
✅ CancelAppointment：Sarah Johnson - 2024-12-19 10:00

Assistant: Cancellation completed successfully.
Would you like to cancel another appointment?
==================================================
Would you like to cancel another appointment?
==================================================

Please enter your choice (yes/no): no

Assistant: Returning to main menu.
```

## Troubleshooting

### Common Installation Issues

#### Python Version Incompatibility
```bash
# Check Python version
python --version

# Install compatible version
conda create -n dentflow_env python=3.9
```

#### Dependency Conflicts
```bash
# Clean installation
pip uninstall -r requirements.txt -y
pip install -r requirements.txt
```

#### OpenAI API Issues
```bash
# Test API key
python -c "import openai; print('OpenAI library works')"

# Check .env file
cat .env
```

### Common Runtime Issues

#### Date Parsing Errors
**Problem**: "Unable to parse time format"
**Solution**: Use clearer time expressions
```
Good: "tomorrow at 3pm", "next Monday 10am", "2024-12-18 15:00"
Avoid: "sometime next week", "afternoon"
```

#### Schedule Conflicts
**Problem**: "This time slot is already booked"
**Solution**: The system will show available alternatives:
```
Available time slots for Dr. Smith on 2024-12-18:
  Morning: 09:00, 09:30, 10:00, 10:30, 11:00, 11:30
  Afternoon: 14:00, 14:30, 15:00, 15:30, 16:00
```

#### File Permission Errors
```bash
# Check file permissions
ls -la csv_schedules/

# Fix permissions if needed
chmod 755 csv_schedules/
chmod 644 csv_schedules/*.csv
```

### Performance Issues

#### Slow Response Times
- Check internet connection
- Verify OpenAI API status
- Consider using faster OpenAI models (gpt-3.5-turbo)

#### Memory Usage
```bash
# Monitor memory usage
python -m memory_profiler main.py

# Optimize CSV reading for large datasets
```

## API Reference

### Main Classes

#### ConversationManager
```python
from conversation_manager import ConversationManager

conversation = ConversationManager()
response = conversation.process_user_input("I want to book tomorrow at 3pm")
```

#### AppointmentManager
```python
from appointment_manager import AppointmentManager

manager = AppointmentManager()
result = manager.add_appointment(appointment_data)
appointments = manager.find_appointments_by_name("John Doe")
```

#### LLMClient
```python
from llm_client import LLMClient

client = LLMClient()
response = client.chat_completion(messages)
```

### Key Functions

#### Date Parsing
```python
from date_parser import EnglishDateParser

parser = EnglishDateParser()
parsed_date = parser.parse_english_date("tomorrow 3pm")
```

#### Intent Detection
```python
from intent_detector import IntentDetector

detector = IntentDetector()
intent = detector.detect_intent("I want to book an appointment")
```

## Development Guide

### Code Structure Guidelines
- Use descriptive variable names
- Add type hints for functions
- Include docstrings for complex functions
- Follow PEP 8 coding standards

### Testing
```bash
# Run unit tests
python -m pytest tests/

# Test with sample data
python main.py --test-mode
```

### Adding New Features
1. Create feature branch
2. Implement functionality in appropriate module
3. Add tests
4. Update documentation
5. Submit pull request

### Debug Mode
```python
# Enable debug logging
import logging
logging.basicConfig(level=logging.DEBUG)

# Use debug prints
print(f"DEBUG: Processing appointment: {appointment_data}")
```

## License

This project is provided as-is for educational and demonstration purposes. Feel free to modify and adapt for your specific use case.

### Third-Party Licenses
- OpenAI API: Subject to OpenAI terms of service
- pandas: BSD 3-Clause License
- dateparser: BSD 3-Clause License

---

**Contact**: For questions or support, please refer to the project documentation or create an issue in the repository.