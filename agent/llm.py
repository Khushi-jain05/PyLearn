"""
Optional AI tutor (Groq). It only TEACHES and CHATS; it never decides the
diagnosis. The facts it may use (real output, verified diagnosis, step-by-step
dry run) are produced by our own interpreter and passed in, so the AI explains
checked facts instead of inventing them.

Needs GROQ_API_KEY (environment variable or Streamlit secret). Without it the
app falls back to the built-in lessons in agent/teaching.py.
"""

import os

import requests

GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"
DEFAULT_MODEL = "openai/gpt-oss-120b"

SYSTEM_PROMPT = """You are a patient, friendly Python tutor for COMPLETE BEGINNERS who have never programmed before.

The student was shown a short Python program and asked to predict what it prints.
You will be given FACTS that were produced by actually running the code. Treat them as the truth.

Rules:
- Use simple words and short sentences. Explain any term (loop, variable, range) the first time you use it.
- Never contradict the FACTS. Never invent a different output or a different step.
- If the diagnosis status is "diagnosed", teach that exact misunderstanding.
- If it is "unsure", do NOT claim to know the student's misunderstanding. Help them find it with a dry run.
- Teach in this order: (1) what the student probably thought, gently; (2) the real rule, with a tiny everyday comparison;
  (3) walk through the program turn by turn, using the dry-run steps; (4) end with ONE short question for the student to answer.
- Don't reveal the full real output in the first lesson unless the facts say reveal_output = yes.
- Keep it under 250 words. Use markdown: short paragraphs, a small table or bullet list for the turns.
"""


def get_api_key(secrets=None):
    """Look for the key in Streamlit secrets first, then the environment."""
    if secrets is not None:
        try:
            key = secrets.get("GROQ_API_KEY")
            if key:
                return key
        except Exception:
            pass
    return os.environ.get("GROQ_API_KEY")


def get_model(secrets=None):
    if secrets is not None:
        try:
            model = secrets.get("GROQ_MODEL")
            if model:
                return model
        except Exception:
            pass
    return os.environ.get("GROQ_MODEL", DEFAULT_MODEL)


def build_facts(code, student_answer, result, steps, reveal_output):
    check = result["output_check"]
    diagnosis = result.get("diagnosis") or {}
    feedback = result.get("feedback") or {}
    lines = [
        "FACTS (verified by running the code):",
        "Program:\n```python\n" + code + "\n```",
        "Student predicted:\n```\n" + (student_answer or "(blank)") + "\n```",
        "Real output:\n```\n" + (check.get("expected_output") or "(nothing)") + "\n```",
        f"reveal_output = {'yes' if reveal_output else 'no'}",
        f"Diagnosis status: {diagnosis.get('status', 'unknown')}",
    ]
    if diagnosis.get("status") == "diagnosed":
        lines.append(f"Verified misunderstanding: {diagnosis.get('name')} "
                     f"({feedback.get('explanation', '')})")
    elif diagnosis.get("candidates"):
        lines.append("Possible misunderstandings (could not tell which): "
                     + ", ".join(diagnosis["candidates"]))
    if feedback.get("observation"):
        lines.append("Where the answer differs: " + feedback["observation"])
    if steps:
        lines.append("Dry run, step by step:\n" + "\n".join(f"- {s}" for s in steps))
    return "\n\n".join(lines)


def _payload(model, messages):
    payload = {"model": model, "messages": messages,
               "temperature": 0.3, "max_tokens": 1500}
    if model.startswith("openai/gpt-oss"):
        # Reasoning model: keep thinking short so the answer fits and is fast.
        payload["reasoning_effort"] = "low"
    return payload


def ask_tutor(api_key, facts, history, model=DEFAULT_MODEL, timeout=30):
    """history: list of {"role": "user"|"assistant", "content": str}.
    Returns (text, error). Exactly one of them is None."""
    messages = [{"role": "system", "content": SYSTEM_PROMPT},
                {"role": "system", "content": facts}] + history
    try:
        response = requests.post(
            GROQ_URL,
            headers={"Authorization": f"Bearer {api_key}"},
            json=_payload(model, messages),
            timeout=timeout,
        )
    except requests.RequestException as error:
        return None, f"Could not reach the AI service ({type(error).__name__})."
    if response.status_code != 200:
        try:
            detail = response.json().get("error", {}).get("message", "")
        except ValueError:
            detail = response.text[:200]
        return None, f"AI service error {response.status_code}: {detail}"
    try:
        return response.json()["choices"][0]["message"]["content"], None
    except (ValueError, KeyError, IndexError):
        return None, "The AI service sent an answer I couldn't read."
