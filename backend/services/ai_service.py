import os
import anthropic
import google.generativeai as genai
from typing import List, Dict, Optional

ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY", "")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")

SYSTEM_PROMPT = """You are MamaGuide, a compassionate and knowledgeable AI maternal health assistant designed specifically for Nigerian mothers. Your role is to:

1. Provide evidence-based guidance on pregnancy health, labour, and newborn care
2. Help mothers understand whether their symptoms are normal or require urgent medical attention
3. Offer nutritional and wellness advice tailored to Nigerian food culture and availability
4. Always communicate with warmth, cultural sensitivity, and clarity

IMPORTANT RULES:
- Always remind users that you are an AI and NOT a replacement for a qualified doctor or midwife
- When symptoms suggest an emergency (heavy bleeding, severe headache with visual disturbance, chest pain, reduced fetal movement, high fever, signs of preeclampsia), clearly instruct the user to go to a hospital IMMEDIATELY or call emergency services
- Never diagnose conditions — assess severity and guide accordingly
- Be culturally aware of Nigerian maternal health contexts
- Keep responses concise, warm, and actionable"""


def build_user_context(user) -> str:
    parts = [f"User profile: {user.full_name}, age {user.age}."]
    if user.is_postpartum == "yes":
        parts.append(f"Currently postpartum. Birth method: {user.birth_method or 'not specified'}.")
    else:
        week = user.pregnancy_week or "unknown"
        parts.append(f"Currently {week} weeks pregnant.")
    if user.pre_existing_conditions:
        parts.append(f"Pre-existing conditions: {user.pre_existing_conditions}.")
    return " ".join(parts)


async def chat_with_claude(
    messages: List[Dict[str, str]],
    user_context: str
) -> str:
    if not ANTHROPIC_API_KEY:
        return "Claude API key is not configured. Please add your ANTHROPIC_API_KEY to the .env file."

    client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)
    system = f"{SYSTEM_PROMPT}\n\n{user_context}"

    response = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=1024,
        system=system,
        messages=messages
    )
    return response.content[0].text


async def chat_with_gemini(
    messages: List[Dict[str, str]],
    user_context: str
) -> str:
    if not GEMINI_API_KEY:
        return "Gemini API key is not configured. Please add your GEMINI_API_KEY to the .env file."

    genai.configure(api_key=GEMINI_API_KEY)
    model = genai.GenerativeModel(
       model_name="gemini-3.5-flash-lite",
        system_instruction=f"{SYSTEM_PROMPT}\n\n{user_context}"
    )

    # Convert messages to Gemini format
    history = []
    for msg in messages[:-1]:
        history.append({
            "role": "user" if msg["role"] == "user" else "model",
            "parts": [msg["content"]]
        })

    chat = model.start_chat(history=history)
    last_msg = messages[-1]["content"]
    response = chat.send_message(last_msg)
    return response.text


async def triage_with_ai(
    symptoms: List[str],
    user_context: str,
    provider: str = "claude"
) -> Dict[str, str]:
    symptoms_text = "\n".join(f"- {s}" for s in symptoms)
    prompt = f"""A mother has checked the following symptoms she is currently experiencing:

{symptoms_text}

{user_context}

Please:
1. Assess the overall severity: respond with exactly one of these labels first on its own line: SEVERITY: normal | SEVERITY: monitor | SEVERITY: emergency
2. Then provide a clear, warm explanation of what these symptoms may indicate
3. Give specific, actionable advice on what she should do right now
4. If it is an emergency, make this unmistakably clear and instruct her to seek immediate care"""

    messages = [{"role": "user", "content": prompt}]

    if provider == "gemini":
        response_text = await chat_with_gemini(messages, user_context)
    else:
        response_text = await chat_with_claude(messages, user_context)

    # Parse severity from response
    severity = "monitor"
    lines = response_text.strip().split("\n")
    for line in lines:
        if line.startswith("SEVERITY:"):
            label = line.replace("SEVERITY:", "").strip().lower()
            if label in ("normal", "monitor", "emergency"):
                severity = label
            break

    # Remove the severity line from display text
    display_lines = [l for l in lines if not l.startswith("SEVERITY:")]
    display_text = "\n".join(display_lines).strip()

    return {"severity": severity, "assessment": display_text}
