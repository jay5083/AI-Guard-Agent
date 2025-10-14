# # llm_module.py
# import os
# from openai import OpenAI

# # Initialize client (it automatically reads OPENAI_API_KEY from your environment)
# client = OpenAI()

# def generate_escalation_text(level: int, context: str = ""):
#     """
#     level: 1 (polite), 2 (firm), 3 (stern/alarm)
#     context: short transcript or scene description to help the model
#     returns: LLM-generated string message
#     """

#     system_prompt = (
#         "You are a friendly but security-aware AI guard assistant. "
#         "Generate a short spoken message (one or two sentences) appropriate "
#         "for the given escalation level. Keep it concise and actionable."
#     )

#     user_prompt = f"Escalation level {level}. Context: {context}. Produce one short line for TTS."

#     try:
#         response = client.chat.completions.create(
#             model="gpt-3.5-turbo",
#             messages=[
#                 {"role": "system", "content": system_prompt},
#                 {"role": "user", "content": user_prompt},
#             ],
#             max_tokens=60,
#             temperature=0.6,
#         )
#         return response.choices[0].message.content.strip()

#     except Exception as e:
#         print("[LLM] Warning - API call failed:", e)
#         # fallback messages
#         if level == 1:
#             return "Hello — who are you and why are you in this room?"
#         elif level == 2:
#             return "Please leave this room immediately. This area is private."
#         else:
#             return "Intruder detected. I'm calling security and authorities now."

# llm_module.py
import os
import google.generativeai as genai

# Configure API key (make sure GEMINI_API_KEY is set in your env)
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

# Pick a valid Gemini model from your list
MODEL_NAME = "models/gemini-flash-latest"

def generate_escalation_text(level: int, context: str = "") -> str:
    """
    Generates a short, actionable message for a security guard assistant
    based on escalation level and camera context.
    """
    prompt = (
        f"Escalation level {level}. Context: {context}. "
        "Generate a short, one-sentence spoken message for a friendly but security-aware guard assistant. "
        "Keep it concise and actionable."
    )

    try:
        response = genai.chat(
            model=MODEL_NAME,
            messages=[
                {"role": "system", "content": "You are a security assistant for a private room."},
                {"role": "user", "content": prompt}
            ],
        )
        # Gemini chat responses are in candidates[0].content
        return response.candidates[0].content.strip()
    except Exception as e:
        print("[LLM] Error generating escalation text:", e)
        # Fallback messages
        fallback = {
            1: "Hello — who are you and why are you in this room?",
            2: "Please leave this room immediately. This area is private.",
            3: "Intruder detected. I'm calling security and authorities now."
        }
        return fallback.get(level, "Intruder detected.")
