# AI-Guard-Agent
## Overview

AI-Guard-Agent is a local AI-driven security assistant that uses computer vision and voice interaction to identify people, detect suspicious activity, and respond intelligently. The system integrates facial recognition, voice interaction (Text-to-Speech and Speech-to-Text), and OpenAI’s GPT model for contextual understanding.

## Features

1. Real-time Person Detection: Detects and tracks humans using your webcam feed.

2. Facial Recognition: Identifies known individuals and alerts for unknown faces.

3. Voice Interaction: Communicates through speech using Text-to-Speech (TTS) and Speech-to-Text (STT).

4. AI Assistant Mode: Responds to security-related or general questions through GPT integration.

5. Audio Alerts: Plays warning or greeting messages depending on the situation.

6. Modular Design: Separated modules for detection, speech, GPT response, and main control.

## Project Structure
AI-Guard-Agent/

├── main.py                # Main execution file (initializes modules and main loop)

├── detector.py            # Handles object/person detection and recognition

├── speech_module.py       # Uses pyttsx3 for system-wide voice output

├── llm_module.py          # Manages GPT model integration for AI conversations

├── requirements.txt       # All required Python dependencies

└── README.md              # Project documentation

## Running the Project

### Step-by-Step Execution

#### 1. Activate your virtual environment
Make sure your virtual environment is activated before running the system.

venv\Scripts\activate

#### 2. Run the main program
Execute the main Python file to start the AI Guard system:

python main.py

#### 3. Voice Activation

i. When you run the program, the AI will greet you through TTS (Text-to-Speech):

[AI TTS] Hello! Say 'guard my room' to activate.

ii. The system will then start listening:

[Listening] timeout=6, phrase_time_limit=4

iii. You must say clearly:

guard my room


#### 4. Guard Mode Activation
Once it recognizes your command, the system will confirm activation:

[User said] guard my room
[AI TTS] Guard mode activated. Starting camera.
Loaded known faces: ['friend1', 'friend2']


i. The webcam will now turn on.

ii. The AI Guard begins real-time person detection and face recognition.

#### 5. Person Detection & Verification

i. If a known person (e.g., friend1 or friend2) is detected, the system stays calm.

ii. If an unknown person is detected, it begins verification:

[AI TTS] Unknown person detected. Starting verification.
[AI TTS] Hello — who are you and why are you in this room?

#### 6. Voice Interaction with Intruder
The AI Guard listens and interprets the intruder’s response:

[Listening] timeout=6, phrase_time_limit=6
[User said] I came here just to visit
[AI TTS] Please leave this room immediately. This area is private.


#### 7. Threat Escalation System
The AI Guard follows a multi-level escalation protocol:

i. Level 1: Polite inquiry
→ “Hello — who are you and why are you in this room?”

ii. Level 2: Warning
→ “Please leave this room immediately. This area is private.”

iii. Level 3: Alert
→ “Intruder detected. I’m calling security and authorities now.”

iv. Level 4: Final alarm
→ “Final warning. Intruder detected.”

Example of full escalation:

[Escalation] Level 1 message: Hello — who are you and why are you in this room? -- reply: I came here just to visit

[Escalation] Level 2 message: Please leave this room immediately. This area is private. -- reply: I don't want to live

[AI TTS] Intruder detected. I'm calling security and authorities now.

[Escalation] Level 3 message: Intruder detected. I'm calling security and authorities now. -- reply: I think this is my room

[AI TTS] Final warning. Intruder detected.


#### 8. Alarm Trigger

i. At the final escalation level, the AI triggers an alarm sound.

ii. This marks the end of the escalation sequence, signaling the highest alert state.

## Dependencies

Core libraries used in this project:

opencv-python

pyttsx3

speechrecognition

threading

openai

dotenv

torch (if using local models)

pygame (for playing sounds)

All dependencies are listed in requirements.txt.
