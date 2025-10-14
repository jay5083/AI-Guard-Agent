# escalation_module.py
import time
import os
from speech_module import speak, listen, generate_content, initialize_gemini_client
from playsound import playsound

ALARM_FILE = os.path.join("assets", "alarm.mp3")  # ensure this exists

class EscalationManager:
    def __init__(self, known_names: list, max_level=3, response_timeout=6):
        self.known_names = [n.lower() for n in known_names]
        self.max_level = max_level
        self.response_timeout = response_timeout
        self.escalation_log = []

        # Initialize Gemini once
        if not initialize_gemini_client():
            print("[LLM] Gemini initialization failed")

    def _is_recognized_by_speech(self, text: str):
        if not text:
            return False
        t = text.lower()
        import re
        for name in self.known_names:
            if re.search(rf"\b{name}\b", t, re.IGNORECASE):
                return name
        for prefix in ["i am ", "i'm ", "im "]:
            if prefix in t:
                candidate = t.split(prefix)[-1].split()[0]
                return candidate
        return False

    def handle_unknown(self, camera_frame_info: str = ""):
        level = 1
        while level <= self.max_level:
            prompt_text = f"Escalation level {level}. Unknown person detected."
            msg = generate_content(prompt_text) or prompt_text  # fallback if LLM fails
            self.escalation_log.append(("level", level, "msg", msg, "time", time.asctime()))

            speak(msg)

            reply = listen(timeout=self.response_timeout, phrase_time_limit=self.response_timeout)
            self.escalation_log.append(("reply", reply, "time", time.asctime()))
            print(f"[Escalation] Level {level} message: {msg} -- reply: {reply}")

            recognized_by_voice = self._is_recognized_by_speech(reply)
            if recognized_by_voice:
                speak(f"Thanks. Recognized as {recognized_by_voice}. Welcome.")
                self.escalation_log.append(("outcome", "allowed", recognized_by_voice, time.asctime()))
                return {"status": "known_by_voice", "name": recognized_by_voice, "level": level, "log": self.escalation_log}

            if level < self.max_level:
                time.sleep(1.0)
                level += 1
            else:
                speak("Final warning. Intruder detected.")
                try:
                    playsound(ALARM_FILE)
                except Exception as e:
                    print("[Escalation] Failed to play alarm:", e)
                self.escalation_log.append(("outcome", "alarm_triggered", time.asctime()))
                return {"status": "alarm", "level": level, "log": self.escalation_log}
