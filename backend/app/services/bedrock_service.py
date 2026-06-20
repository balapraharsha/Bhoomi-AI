"""
BhoomiAI — Reasoning Service (Amazon Bedrock)
----------------------------------------------------
This is where the "Neighbour Farmer" persona and guardrails (see
app/prompts/farming_prompts.py) actually get executed against a model.

We call Anthropic's Claude through Amazon Bedrock rather than the direct
Anthropic API for two reasons relevant to the brief:
  1. The brief explicitly wants AWS at the centre of the architecture.
  2. Bedrock keeps inference inside the farmer's data residency region
     (ap-south-1 / Mumbai) which matters for a real deployment, even if
     it's a nice-to-have for a prototype.

All four conversation flows (diagnosis, weather/market, education, general)
funnel through `invoke_model()` with a flow-specific user prompt but the SAME
system persona + guardrails + JSON schema — this consistency is what keeps
the "Neighbour Farmer" voice stable across every feature.
"""

import asyncio
import json
import boto3

from app.config import settings
from app.prompts.farming_prompts import SYSTEM_PERSONA


def _get_bedrock_client():
    session = boto3.Session(
        aws_access_key_id=settings.aws_access_key_id or None,
        aws_secret_access_key=settings.aws_secret_access_key or None,
        region_name=settings.aws_region,
    )
    return session.client("bedrock-runtime")


async def invoke_model(user_prompt: str) -> dict:
    """
    Sends the persona + user prompt to Claude via Bedrock and parses the
    enforced JSON response. Falls back to mock mode if AWS isn't configured.

    Returns the parsed dict matching the schema in SYSTEM_PERSONA's
    OUTPUT FORMAT section.
    """
    if settings.enable_mock_mode or not settings.aws_access_key_id:
        return await _mock_invoke(user_prompt)

    bedrock = _get_bedrock_client()

    body = {
        "anthropic_version": "bedrock-2023-05-31",
        "max_tokens": 600,
        "system": SYSTEM_PERSONA,
        "messages": [{"role": "user", "content": user_prompt}],
        "temperature": 0.4,  # lower temperature: farming advice should be consistent, not creative
    }

    response = bedrock.invoke_model(
        modelId=settings.bedrock_model_id,
        body=json.dumps(body),
        contentType="application/json",
        accept="application/json",
    )

    response_body = json.loads(response["body"].read())
    raw_text = response_body["content"][0]["text"]

    return _safe_parse_json(raw_text)


def _safe_parse_json(raw_text: str) -> dict:
    """
    The model is instructed to return ONLY JSON, but we defensively strip
    markdown code fences in case the model wraps it anyway — this is the
    single most common real-world failure mode for "JSON-only" prompts.
    """
    cleaned = raw_text.strip()
    if cleaned.startswith("```"):
        cleaned = cleaned.split("```")[1]
        if cleaned.startswith("json"):
            cleaned = cleaned[4:]
    try:
        return json.loads(cleaned.strip())
    except json.JSONDecodeError:
        # Last-resort guardrail: never let a malformed response crash the
        # farmer's interaction — degrade to an honest "couldn't process" reply.
        return {
            "spoken_response": "Maaf karna bhai, mujhe samajhne mein thodi gadbad ho gayi. Phir se bol sakte ho?",
            "display_text": "Could not process response — please try again.",
            "confidence": 0.0,
            "category": "low_confidence",
            "visual_cue": "none",
            "needs_human_expert": False,
            "follow_up_question": None,
        }


async def _mock_invoke(user_prompt: str) -> dict:
    """
    Mock mode — returns a realistic, schema-correct example response so the
    full frontend flow (including visual cues, confidence meter, and persona
    tone) is demoable without AWS credentials configured.

    The mock inspects which prompt template was used (visible from distinctive
    section headers injected by each template) so that a live demo without
    AWS keys still shows believably different responses per feature, not the
    same canned diagnosis for every question.
    """
    await asyncio.sleep(0.9)

    if "RETRIEVED REFERENCE DATA" in user_prompt:  # weather/market template
        return {
            "spoken_response": "Bhai, kal mausam mein halki baarish ka chance hai aur tamatar ka bhav aaj mandi mein thoda upar gaya hai. Mera salah — agar fasal taiyar hai toh aaj ya kal subah jaldi bech de, baarish ke baad bhav gir sakta hai.",
            "display_text": "Rain likely tomorrow, tomato prices up today — sell before the rain if ready.",
            "confidence": 0.74,
            "category": "market",
            "visual_cue": "rupee_up",
            "needs_human_expert": False,
            "follow_up_question": "Kitni fasal taiyar hai bechne ke liye?",
        }
    elif "MULTILEVEL" in user_prompt or "EDUCATION" in user_prompt:
        return {
            "spoken_response": "Dekho, multilevel farming matlab ek hi khet mein different height ke crops lagana — jaise neeche haldi, beech mein kele, aur upar coconut ke ped. Sab apni jagah lete hain, paani-dhoop sab share karte hain, jaise ek joint family ek ghar mein rehti hai.",
            "display_text": "Multilevel farming = layered crops sharing space, like a joint family sharing a house.",
            "confidence": 0.88,
            "category": "education",
            "visual_cue": "book",
            "needs_human_expert": False,
            "follow_up_question": "Tumhare khet mein abhi kaunsi fasal hai?",
        }
    else:  # disease diagnosis template (default)
        return {
            "spoken_response": "Bhai, yeh jo tune bataya — patte peele ho rahe hain — yeh lagta hai nitrogen ki kami ya halka blight hai. Neem oil spray kar, paanch ml prati litre paani mein, paanch din tak. Aur dhyan rakhna, upar se seedha urea mat daalna patton par, nuksaan hoga.",
            "display_text": "Likely nitrogen deficiency or early blight — neem oil spray recommended.",
            "confidence": 0.82,
            "category": "disease_diagnosis",
            "visual_cue": "leaf_warning",
            "needs_human_expert": False,
            "follow_up_question": "Kitne din se patte aise dikh rahe hain?",
        }
