# speech_module.py
import pyttsx3
import threading
import queue
import time
import speech_recognition as sr
import google.generativeai as genai
import sys

# ==============================
# TTS queue & worker
# ==============================
_speak_queue = queue.Queue()
_recognizer = sr.Recognizer()

def _tts_worker():
    engine = pyttsx3.init()
    engine.setProperty('rate', 175)
    engine.setProperty('volume', 1.0)
    voices = engine.getProperty('voices')
    if voices:
        engine.setProperty('voice', voices[0].id)

    while True:
        text = _speak_queue.get()
        if text is None:
            break
        try:
            print("[AI TTS]", text)
            engine.say(text)
            engine.runAndWait()
        except Exception as e:
            print("[TTS ERROR]", e)
        _speak_queue.task_done()
        time.sleep(0.2)

_tts_thread = threading.Thread(target=_tts_worker, daemon=True)
_tts_thread.start()

def speak(text):
    """Queue the text to TTS worker."""
    _speak_queue.put(text)

# ==============================
# Speech recognition
# ==============================
def listen(timeout=6, phrase_time_limit=4):
    """Safe listening wrapper with timeout."""
    try:
        with sr.Microphone() as source:
            _recognizer.adjust_for_ambient_noise(source, duration=0.6)
            print(f"[Listening] timeout={timeout}, phrase_time_limit={phrase_time_limit}")
            audio = _recognizer.listen(source, timeout=timeout, phrase_time_limit=phrase_time_limit)
        try:
            text = _recognizer.recognize_google(audio)
            print("[User said]", text)
            return text.lower()
        except sr.UnknownValueError:
            print("[Listening] couldn't understand")
            return ""
        except sr.RequestError as e:
            print("[Listening] RequestError:", e)
            return ""
    except sr.WaitTimeoutError:
        print("[Listening] timed out (no speech)")
        return ""
    except Exception as e:
        print("[Listening] Unexpected error:", e)
        return ""

# ==============================
# Gemini LLM Integration
# ==============================
API_KEY = "AIzaSyAPM35S_CdNXBBa6BAP8K2vSbF4DCYF4DY"
MODEL_NAME = "gemini-2.5-flash-preview-05-20"
SYSTEM_INSTRUCTION = "You are a professional storyteller providing short, informative, or escalation text."

_model = None

def initialize_gemini_client():
    """Initialize Gemini client."""
    global _model
    if not API_KEY:
        print("ERROR: API key missing")
        sys.exit(1)
    try:
        genai.configure(api_key=API_KEY)
        _model = genai.GenerativeModel(
            model_name=MODEL_NAME,
            system_instruction=SYSTEM_INSTRUCTION
        )
        return True
    except Exception as e:
        print(f"Failed to initialize Gemini: {e}")
        return False

def generate_content(prompt, max_retries=5):
    """Generate content using Gemini LLM with retries."""
    global _model
    if _model is None:
        print("ERROR: Gemini model not initialized")
        return None

    for attempt in range(max_retries):
        try:
            print(f"[LLM] Attempt {attempt+1}/{max_retries}")
            response = _model.generate_content(contents=prompt)
            return response.text
        except Exception as e:
            print(f"[LLM] Error: {e}")
            if attempt < max_retries - 1:
                time.sleep(2 ** attempt)
            else:
                return None

# ==============================
# Test
# ==============================
if __name__ == "__main__":
    if initialize_gemini_client():
        speak("TTS test complete.")
        print(generate_content("Write a funny story about a cat."))
