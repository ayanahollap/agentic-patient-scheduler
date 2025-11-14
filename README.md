# Agentic Patient Scheduler

An intelligent conversational AI agent for healthcare appointment scheduling. The system uses Large Language Models combined with a deterministic state machine to autonomously collect and validate patient information through natural conversation.

## Overview

This project demonstrates an agentic AI architecture where an LLM-powered agent manages a multi-step conversation flow while ensuring data quality through comprehensive validation. The system collects patient demographics, insurance information, and schedules appointments with available healthcare providers.

## Technical Stack

- **Language**: Python 3.8+
- **LLM**: LLaMA 3.3 70B via Groq API
- **Architecture**: State Machine + LLM Hybrid
- **Validation**: Regex-based with business rule enforcement

## Project Structure

```
.
├── agent.py          # Main agent with state machine and conversation logic
├── data.py           # Provider database and query functions
└── validators.py     # Input validation functions
```

## Key Features

- **9-State Conversation Flow**: Greeting → Name → DOB → Insurance → Address → Provider Selection → Confirmation
- **Comprehensive Validation**: Name, date of birth, insurance, address, and chief complaint validation
- **LLM Integration**: Natural language responses using Groq API
- **Error Handling**: Automatic retry with helpful error messages
- **Provider Matching**: Mock database with 3 providers and available time slots

## Installation

### Prerequisites

- Python 3.8 or higher
- Groq API key (free at https://console.groq.com/)

### Setup

1. Clone the repository:
```bash
git clone https://github.com/yourusername/agentic-patient-scheduler.git
cd agentic-patient-scheduler
```

2. Create and activate virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

## Usage

Run the agent:
```bash
python agent.py
```

When prompted, enter your Groq API key. The agent will guide you through the appointment scheduling process.

### Example Interaction

```
Agent: Hello! I'm here to help schedule your appointment. What's your full name?
You: John Smith

Agent: Thank you John Smith. What's your date of birth? (MM/DD/YYYY)
You: 03/15/1985

Agent: What's your insurance company?
You: Blue Cross

Agent: Insurance ID number? (Type 'skip' if you don't have it)
You: BC123456

Agent: What's the reason for your visit?
You: Annual checkup

Agent: I need your address.
       Format: Street, City, State ZIP
You: 123 Main St, San Francisco, CA 94102

[Provider selection and time slot booking follows]
```

## Architecture

### State Machine Design

The agent implements a finite state machine with the following states:

1. **greeting**: Initial greeting
2. **name**: Collect and validate full name
3. **dob**: Collect and validate date of birth
4. **insurance_payer**: Collect insurance company
5. **insurance_id**: Collect insurance ID (optional)
6. **complaint**: Collect chief complaint/reason for visit
7. **address**: Collect and validate complete address
8. **provider**: Provider and time slot selection
9. **confirmation**: Display final summary

Each state includes validation logic and transitions to the next state only after successful validation.

### Validation Rules

**Name**:
- Minimum 2 characters
- Contains both first and last name
- Only letters, spaces, hyphens, apostrophes

**Date of Birth**:
- Format: MM/DD/YYYY
- Not in the future
- Age between 0-120 years

**Insurance**:
- Payer: Minimum 2 characters, alphanumeric
- ID: Minimum 3 characters (optional)

**Address**:
- Street: Minimum 5 characters, must contain house number
- City: Minimum 2 characters, letters only
- State: Exactly 2 letters
- ZIP: Exactly 5 digits

**Chief Complaint**:
- Minimum 3 characters
- Must contain at least one letter

### LLM Configuration

```python
model="llama-3.3-70b-versatile"
temperature=0.7
max_tokens=150
```

The agent uses dynamic system prompts that change based on the current conversation state, ensuring contextually appropriate responses.

## Implementation Details

### Hybrid Architecture

The project uses a hybrid approach:
- **LLM**: Generates natural language responses for conversational flow
- **Deterministic Logic**: Handles state transitions and data validation

This ensures reliable data collection while maintaining a natural user experience.

### Data Storage

Currently uses in-memory storage (data is lost when the program exits). The `patient_data` dictionary stores:
- Personal information (name, DOB)
- Insurance details
- Address (with validation status)
- Appointment details (provider, time)


## Acknowledgments

- Groq for LLM inference platform
- Meta AI for LLaMA 3.3 model
