"""llm.py: the AI extractor, using Google Gemini (free key).

The trick that makes this reliable is "structured output": we hand Gemini the
CarSpec schema and it must reply with JSON in exactly that shape. No parsing of
free text, no "Sure! Here are the specs...".

To switch to another AI later (Claude, Groq, Ollama), write one more function
with the same signature: extract(text) -> CarSpec. Nothing else changes.
"""

import os

from dotenv import load_dotenv

from .schema import CarSpec

load_dotenv()

PROMPT = """You read Indian car web pages and brochures and fill in a spec sheet.
Rules:
- Use ONLY facts written in the text below. If a fact is missing, leave it null.
- Prices: ex-showroom only, in lakh rupees (1 crore = 100 lakh). Ignore on-road and EMI prices.
- If several values are given for different variants, use the range ends (lowest/highest) for price,
  and the highest for power, torque and engine size.

TEXT:
"""


def extract(text: str, model: str | None = None) -> CarSpec:
    from google import genai             # imported here so tests run without a key

    key = os.environ.get("GEMINI_API_KEY")
    if not key:
        raise SystemExit("No GEMINI_API_KEY. Copy .env.example to .env and paste your free key from aistudio.google.com")
    client = genai.Client(api_key=key)
    reply = client.models.generate_content(
        model=model or os.environ.get("GEMINI_MODEL", "gemini-2.5-flash"),
        contents=PROMPT + text[:60_000],     # pages are ~5k chars; the cap guards against huge PDFs
        config={"response_mime_type": "application/json", "response_schema": CarSpec, "temperature": 0},
    )
    return reply.parsed if isinstance(reply.parsed, CarSpec) else CarSpec.model_validate_json(reply.text)
