# # escalation_module.py
# import time
# import os
# from speech_module import speak, listen, generate_content, initialize_gemini_client
# from playsound import playsound

# ALARM_FILE = os.path.join("assets", "alarm.mp3")  # ensure this exists

# class EscalationManager:
#     def __init__(self, known_names: list, max_level=3, response_timeout=6):
#         self.known_names = [n.lower() for n in known_names]
#         self.max_level = max_level
#         self.response_timeout = response_timeout
#         self.escalation_log = []

#         # Initialize Gemini once
#         if not initialize_gemini_client():
#             print("[LLM] Gemini initialization failed")

#     def _is_recognized_by_speech(self, text: str):
#         if not text:
#             return False
#         t = text.lower()
#         import re
#         for name in self.known_names:
#             if re.search(rf"\b{name}\b", t, re.IGNORECASE):
#                 return name
#         for prefix in ["i am ", "i'm ", "im "]:
#             if prefix in t:
#                 candidate = t.split(prefix)[-1].split()[0]
#                 return candidate
#         return False

#     def handle_unknown(self, camera_frame_info: str = ""):
#         level = 1
#         while level <= self.max_level:
#             prompt_text = f"Escalation level {level}. Unknown person detected."
#             msg = generate_content(prompt_text) or prompt_text  # fallback if LLM fails
#             self.escalation_log.append(("level", level, "msg", msg, "time", time.asctime()))

#             speak(msg)

#             reply = listen(timeout=self.response_timeout, phrase_time_limit=self.response_timeout)
#             self.escalation_log.append(("reply", reply, "time", time.asctime()))
#             print(f"[Escalation] Level {level} message: {msg} -- reply: {reply}")

#             recognized_by_voice = self._is_recognized_by_speech(reply)
#             if recognized_by_voice:
#                 speak(f"Thanks. Recognized as {recognized_by_voice}. Welcome.")
#                 self.escalation_log.append(("outcome", "allowed", recognized_by_voice, time.asctime()))
#                 return {"status": "known_by_voice", "name": recognized_by_voice, "level": level, "log": self.escalation_log}

#             if level < self.max_level:
#                 time.sleep(1.0)
#                 level += 1
#             else:
#                 speak("Final warning. Intruder detected.")
#                 try:
#                     playsound(ALARM_FILE)
#                 except Exception as e:
#                     print("[Escalation] Failed to play alarm:", e)
#                 self.escalation_log.append(("outcome", "alarm_triggered", time.asctime()))
#                 return {"status": "alarm", "level": level, "log": self.escalation_log}



import time
import os
from speech_module import speak, listen, generate_content, initialize_gemini_client
from playsound import playsound

ALARM_FILE = os.path.join("assets", "alarm.wav")  # ensure this exists

class EscalationManager:
    def __init__(self, known_names: list, max_level=4, response_timeout=6):
        self.known_names = [n.lower() for n in known_names]
        self.max_level = max_level
        self.response_timeout = response_timeout
        self.escalation_log = []

        # Initialize Gemini (or any LLM)
        if not initialize_gemini_client():
            print("[LLM] Gemini initialization failed")

    def _is_recognized_by_speech(self, text: str):
        """Check if intruder identifies themselves as a known person."""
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

    def _generate_escalation_message(self, level: int):
        """Use LLM to generate varied escalation messages depending on the level."""
        level_prompts = {
            1: (
                "Level 1 – Inquiry:\n"
                "You are a polite AI security system. Greet the unknown person and ask who they are and why they are in this room. "
                "Use a calm and formal tone, similar to: 'Hello — who are you and why are you in this room?'"
            ),
            2: (
                "Level 2 – Warning:\n"
                "The intruder did not respond clearly. Issue a firm but polite warning, asking them to leave the room immediately. "
                "Example tone: 'Please leave this room immediately. This area is private.'"
            ),
            3: (
                "Level 3 – Threat Escalation:\n"
                "The intruder is still present. Now use a more serious tone, stating that security and authorities will be alerted. "
                "Example: 'Intruder detected. I’m calling security and authorities now.'"
            ),
            4: (
                "Level 4 – Final Alarm:\n"
                "The intruder has not complied. Announce a final audible alarm or warning in a concise, urgent message."
            )
        }

        base_prompt = level_prompts.get(level, "Generate a security escalation message.")
        msg = generate_content(base_prompt)

        if not msg or len(msg.strip()) == 0:
            # fallback messages
            defaults = {
                1: "Hello — who are you and why are you in this room?",
                2: "Please leave this room immediately. This area is private.",
                3: "Intruder detected. I’m calling security and authorities now.",
                4: "Final alarm triggered. Authorities have been alerted."
            }
            msg = defaults.get(level, "Security alert.")
        return msg.strip()

    def handle_unknown(self, camera_frame_info: str = ""):
        """Main escalation sequence when an unknown person is detected."""
        level = 1
        while level <= self.max_level:
            msg = self._generate_escalation_message(level)
            self.escalation_log.append(("level", level, "msg", msg, "time", time.asctime()))
            speak(msg)

            # Wait for response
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
                final_msg = self._generate_escalation_message(level)
                speak(final_msg)
                try:
                    playsound(ALARM_FILE)
                except Exception as e:
                    print("[Escalation] Failed to play alarm:", e)
                self.escalation_log.append(("outcome", "alarm_triggered", time.asctime()))
                return {"status": "alarm", "level": level, "log": self.escalation_log}
