"""
BhoomiAI — API Routes
-----------------------------
Orchestrates the full voice pipeline: audio in -> Transcribe -> retrieval ->
Bedrock (persona + guardrails) -> Polly -> structured JSON + audio out.

Two main flows matching the brief's chosen requirement pair:
  POST /api/diagnose        — Disease Identification & Treatment
  POST /api/weather-market   — Weather & Market Intelligence
  POST /api/voice-query      — Unified endpoint: auto-routes by intent
                                (used by the frontend's single mic button)
"""

import base64
from fastapi import APIRouter, UploadFile, File, Form, HTTPException
from pydantic import BaseModel

from app.services import (
    transcribe_service,
    polly_service,
    bedrock_service,
    weather_market_service,
    dynamodb_service,
)
from app.services.retrieval import retrieve_relevant_knowledge
from app.prompts.farming_prompts import (
    DISEASE_DIAGNOSIS_PROMPT_TEMPLATE,
    WEATHER_MARKET_PROMPT_TEMPLATE,
    EDUCATION_PROMPT_TEMPLATE,
)

router = APIRouter(prefix="/api")


class TextQueryRequest(BaseModel):
    farmer_id: str = "demo_farmer"
    region: str = "Haryana"
    crop_name: str = "tomato"
    query_text: str


def _classify_intent(query_text: str) -> str:
    """
    Lightweight intent router for the prototype. Production version would use
    a small classification call to Bedrock itself, or intent tags from the
    frontend UI (which feature card the farmer tapped before speaking).
    """
    text = query_text.lower()
    weather_words = ["mausam", "weather", "rain", "baarish", "garmi", "thand"]
    market_words = ["bhav", "price", "mandi", "rate", "bazaar", "bazaar"]
    education_words = ["kaise kare", "samjhao", "kya hota hai", "explain", "multilevel", "intercrop"]

    if any(w in text for w in weather_words) or any(w in text for w in market_words):
        return "weather_market"
    if any(w in text for w in education_words):
        return "education"
    return "diagnosis"


async def _run_pipeline(farmer_id: str, region: str, crop_name: str, query_text: str) -> dict:
    """
    Shared orchestration: classify -> build grounded prompt -> call Bedrock ->
    synthesize speech -> log to DynamoDB -> return everything frontend needs.
    """
    intent = _classify_intent(query_text)

    if intent == "diagnosis":
        retrieved_context = retrieve_relevant_knowledge(query_text, crop_name)
        prompt = DISEASE_DIAGNOSIS_PROMPT_TEMPLATE.format(
            retrieved_context=retrieved_context,
            crop_name=crop_name,
            region=region,
            farmer_query=query_text,
        )
    elif intent == "weather_market":
        weather_data = await weather_market_service.get_weather(region)
        market_data = await weather_market_service.get_market_price(crop_name, region)
        prompt = WEATHER_MARKET_PROMPT_TEMPLATE.format(
            weather_data=weather_data,
            market_data=market_data,
            region=region,
            crop_name=crop_name,
            farmer_query=query_text,
        )
    else:  # education
        prompt = EDUCATION_PROMPT_TEMPLATE.format(farmer_query=query_text, region=region)

    ai_response = await bedrock_service.invoke_model(prompt)
    speech = await polly_service.synthesize_speech(ai_response["spoken_response"])

    await dynamodb_service.log_conversation(
        farmer_id, query_text, ai_response.get("category", intent), ai_response.get("confidence", 0)
    )

    return {
        "intent": intent,
        "transcribed_text": query_text,
        "ai_response": ai_response,
        "audio_base64": speech["audio_base64"],
        "audio_format": speech["format"],
        "audio_is_mock": speech["mock"],
    }


@router.post("/voice-query")
async def voice_query(
    audio: UploadFile = File(...),
    farmer_id: str = Form("demo_farmer"),
    region: str = Form("Haryana"),
    crop_name: str = Form("tomato"),
):
    """
    Full voice-in, voice-out pipeline. This is what the mic button calls.
    """
    audio_bytes = await audio.read()
    if len(audio_bytes) == 0:
        raise HTTPException(status_code=400, detail="Empty audio file received.")

    transcription = await transcribe_service.transcribe_audio(audio_bytes, audio.filename or "clip.wav")
    result = await _run_pipeline(farmer_id, region, crop_name, transcription["text"])
    result["transcription_is_mock"] = transcription["mock"]
    result["detected_language"] = transcription["detected_language"]
    return result


@router.post("/text-query")
async def text_query(request: TextQueryRequest):
    """
    Text fallback for demo environments without microphone access (e.g. a
    judge testing on a laptop without granting mic permissions). Skips
    Transcribe, runs the same reasoning + TTS pipeline.
    """
    result = await _run_pipeline(
        request.farmer_id, request.region, request.crop_name, request.query_text
    )
    result["transcription_is_mock"] = False
    result["detected_language"] = "text-input"
    return result


@router.get("/farmer/{farmer_id}")
async def get_farmer(farmer_id: str):
    profile = await dynamodb_service.get_farmer_profile(farmer_id)
    if not profile:
        raise HTTPException(status_code=404, detail="Farmer profile not found.")
    return profile


@router.get("/health")
async def health_check():
    from app.config import settings
    return {
        "status": "ok",
        "mock_mode": settings.enable_mock_mode,
        "aws_configured": bool(settings.aws_access_key_id),
        "region": settings.aws_region,
    }
