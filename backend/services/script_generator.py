import json
import logging
import os

import httpx
from dotenv import load_dotenv

load_dotenv()
logging.basicConfig(level=logging.INFO)

LLM_PROVIDER = os.environ.get("LLM_PROVIDER", "none").strip().lower()
LLM_MODEL = os.environ.get("LLM_MODEL", "").strip()
LLM_API_KEY = os.environ.get("LLM_API_KEY", "").strip()
LLM_BASE_URL = os.environ.get("LLM_BASE_URL", "").strip().rstrip("/")

LEGACY_GEMINI_KEY = os.environ.get("GEMINI_API_KEY", "").strip()

TEMPLATE_PROMPTS = {
    "pov_ranking": """You are a YouTube scriptwriter for viral ranking videos.
Create a script for a "{topic}" video with exactly {num_sections} ranking levels.
Return ONLY valid JSON with this exact structure:
{{
  "title": "video title (clickbait, under 60 chars)",
  "sections": [
    {{
      "rank": 1,
      "label": "level label (e.g. SCHOOL OUTCAST)",
      "narration": "narration text for this level (2-4 sentences, engaging)",
      "image_prompt": "detailed image prompt for AI art generation, cinematic, high quality"
    }}
  ]
}}
Ranks go from lowest to highest (1 = worst/lowest, {num_sections} = best/highest).
Make narration engaging, conversational, and build suspense.""",

    "historical": """You are a YouTube scriptwriter for historical documentary channels like EconomyRewind.
Create a script about "{topic}" with exactly {num_sections} chronological sections.
Return ONLY valid JSON with this exact structure:
{{
  "title": "documentary-style title (compelling, under 60 chars)",
  "sections": [
    {{
      "rank": 1,
      "label": "section title (e.g. The Beginning)",
      "narration": "narration text (3-5 sentences, authoritative but engaging)",
      "image_prompt": "detailed image prompt for historical scene, 18th century painting style, oil on canvas, dramatic lighting"
    }}
  ]
}}
Tell a compelling story with historical accuracy. Build narrative tension.""",

    "story": """You are a YouTube scriptwriter for story-driven channels.
Create a script for "{topic}" with exactly {num_sections} story beats.
Return ONLY valid JSON with this exact structure:
{{
  "title": "story title (gripping, under 60 chars)",
  "sections": [
    {{
      "rank": 1,
      "label": "story beat label (e.g. The Setup)",
      "narration": "narration text (3-5 sentences, vivid and cinematic)",
      "image_prompt": "detailed image prompt, cinematic still, dramatic lighting, realistic 3D render style"
    }}
  ]
}}
Use classic storytelling structure. Make each section end with tension or curiosity.""",
}


def _extract_json_object(raw: str) -> dict:
    start = raw.find("{")
    if start == -1:
        raise ValueError(f"No JSON object in response: {raw[:300]}")

    depth = 0
    end = -1
    for i, ch in enumerate(raw[start:], start):
        if ch == "{":
            depth += 1
        elif ch == "}":
            depth -= 1
            if depth == 0:
                end = i + 1
                break

    if end == -1:
        raise ValueError(f"Unclosed JSON object in response: {raw[:300]}")

    text = raw[start:end]
    logging.info("EXTRACTED JSON:\n%s", text[:500])
    return json.loads(text)


def _build_prompt(topic: str, template: str, num_sections: int) -> str:
    prompt_template = TEMPLATE_PROMPTS.get(template, TEMPLATE_PROMPTS["pov_ranking"])
    return prompt_template.format(topic=topic, num_sections=num_sections)


def _generate_with_gemini(prompt: str) -> str:
    api_key = LLM_API_KEY or LEGACY_GEMINI_KEY
    if not api_key:
        raise ValueError("Missing LLM_API_KEY. Set it in backend/.env for LLM_PROVIDER=gemini.")

    import google.generativeai as genai

    genai.configure(api_key=api_key)
    model_name = LLM_MODEL or "gemini-1.5-flash"
    model = genai.GenerativeModel(model_name)

    response = model.generate_content(
        prompt,
        generation_config=genai.GenerationConfig(
            temperature=0.8,
        ),
    )
    return response.text


def _generate_with_ollama(prompt: str) -> str:
    base_url = LLM_BASE_URL or "http://localhost:11434"
    model_name = LLM_MODEL or "llama3.1"

    with httpx.Client(timeout=120.0) as client:
        response = client.post(
            f"{base_url}/api/generate",
            json={
                "model": model_name,
                "prompt": prompt,
                "stream": False,
                "options": {"temperature": 0.8},
            },
        )
        response.raise_for_status()
        data = response.json()

    return data.get("response", "")


def _generate_with_openai_compatible(prompt: str) -> str:
    if not LLM_API_KEY:
        raise ValueError(
            "Missing LLM_API_KEY. Set it in backend/.env for LLM_PROVIDER=openai_compatible."
        )
    if not LLM_BASE_URL:
        raise ValueError(
            "Missing LLM_BASE_URL. Example: https://api.openai.com/v1 or another compatible endpoint."
        )

    model_name = LLM_MODEL or "gpt-4o-mini"

    with httpx.Client(timeout=120.0) as client:
        response = client.post(
            f"{LLM_BASE_URL}/chat/completions",
            headers={"Authorization": f"Bearer {LLM_API_KEY}"},
            json={
                "model": model_name,
                "messages": [
                    {
                        "role": "system",
                        "content": "Return only valid JSON. Do not wrap it in Markdown.",
                    },
                    {"role": "user", "content": prompt},
                ],
                "temperature": 0.8,
            },
        )
        response.raise_for_status()
        data = response.json()

    return data["choices"][0]["message"]["content"]


def generate_script(topic: str, template: str, num_sections: int) -> dict:
    prompt = _build_prompt(topic, template, num_sections)

    if LLM_PROVIDER in {"", "none", "manual"}:
        raise ValueError(
            "LLM script generation is disabled. Set LLM_PROVIDER to gemini, ollama, "
            "or openai_compatible in backend/.env, or write the script manually in the UI."
        )

    if LLM_PROVIDER == "gemini":
        raw = _generate_with_gemini(prompt)
    elif LLM_PROVIDER == "ollama":
        raw = _generate_with_ollama(prompt)
    elif LLM_PROVIDER in {"openai", "openai_compatible", "compatible"}:
        raw = _generate_with_openai_compatible(prompt)
    else:
        raise ValueError(
            f"Unsupported LLM_PROVIDER '{LLM_PROVIDER}'. Use gemini, ollama, or openai_compatible."
        )

    logging.info("RAW MODEL RESPONSE:\n%s", raw[:800])
    return _extract_json_object(raw)
