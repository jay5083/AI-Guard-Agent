# main.py
import time
from face_recog_module import FaceRecognizer
from speech_module import speak, listen
from escalation import EscalationManager
import cv2

def run_guard():
    # greet & ask for activation
    speak("Hello! Say 'guard my room' to activate.")
    cmd = listen(timeout=6, phrase_time_limit=4)
    if "guard" in cmd or "guard my room" in cmd:
        speak("Guard mode activated. Starting camera.")
    else:
        speak("No activation command detected. Exiting.")
        return

    # instantiate recognizer and escalation manager
    face_recog = FaceRecognizer()
    escalation_mgr = EscalationManager(known_names=face_recog.known_face_names)

    cap = cv2.VideoCapture(0)
    # small cooldown to avoid repeated escalation when same unknown is seen
    last_intruder_time = 0
    intruder_cooldown_sec = 25

    while True:
        ret, frame = cap.read()
        if not ret:
            continue

        rgb = frame[:, :, ::-1]
        face_locations, names = face_recog.recognize_faces_in_frame(rgb)  # see note below

        for (top, right, bottom, left), name in zip(face_locations, names):
            color = (0,255,0) if name != "Unknown" else (0,0,255)
            cv2.rectangle(frame, (left, top), (right, bottom), color, 2)
            cv2.putText(frame, name, (left, top-10), cv2.FONT_HERSHEY_SIMPLEX, 0.7, color, 2)

            if name == "Unknown":
                now = time.time()
                # avoid re-triggering escalation continuously
                if now - last_intruder_time > intruder_cooldown_sec:
                    last_intruder_time = now
                    # Pause camera display loop, run escalation
                    cv2.imshow("AI Guard Camera", frame)
                    cv2.waitKey(1)
                    speak("Unknown person detected. Starting verification.")
                    # provide optional context like "seen at front of room"
                    context = f"Unknown seen at {time.asctime()}"
                    result = escalation_mgr.handle_unknown(camera_frame_info=context)
                    print("[Escalation result]", result)
                    # If known by voice, you may mark the person as trusted for this session
                    if result.get("status") == "known_by_voice":
                        speak("Access granted for this person.")
                    elif result.get("status") == "alarm":
                        speak("Alarm triggered. Authorities will be notified.")
                        # Optionally record video or send notifications here

        cv2.imshow("AI Guard Camera", frame)
        if cv2.waitKey(1) & 0xFF == ord('q'):
            speak("Shutting down guard. Goodbye.")
            break

    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    run_guard()
