"""
BhoomiAI — Text-to-Speech Service (Amazon Polly)
------------------------------------------------------
Converts the AI's "spoken_response" text into natural-sounding audio.

Notes on voice choice:
  - Polly's "Kajal" (neural, hi-IN) gives a natural Hindi voice; for genuinely
    code-mixed Hinglish, Polly handles embedded English reasonably well within
    a Hindi voice context — good enough for a prototype. Production-grade
    Hinglish TTS would likely use Amazon Polly's SSML phoneme tags or a
    fine-tuned third-party voice — documented as a roadmap item in the README.
  - Output format is mp3, streamed back to the frontend as base64 so the React
    app can play it directly without a second round-trip to fetch a file.
"""

import asyncio
import base64
import boto3

from app.config import settings


def _get_polly_client():
    session = boto3.Session(
        aws_access_key_id=settings.aws_access_key_id or None,
        aws_secret_access_key=settings.aws_secret_access_key or None,
        region_name=settings.aws_region,
    )
    return session.client("polly")


async def synthesize_speech(text: str) -> dict:
    """
    Returns: {"audio_base64": str, "format": "mp3", "mock": bool}
    """
    if settings.enable_mock_mode or not settings.aws_access_key_id:
        return await _mock_synthesize(text)

    polly = _get_polly_client()

    response = polly.synthesize_speech(
        Text=text,
        OutputFormat="mp3",
        VoiceId=settings.polly_voice_id,
        Engine=settings.polly_engine,
        LanguageCode="hi-IN",
    )

    audio_stream = response["AudioStream"].read()
    audio_base64 = base64.b64encode(audio_stream).decode("utf-8")

    return {"audio_base64": audio_base64, "format": "mp3", "mock": False}


async def _mock_synthesize(text: str) -> dict:
    """
    Mock mode returns an empty/silent placeholder marker. The frontend should
    detect mock=True and show a "voice playback needs AWS credentials" badge
    rather than attempting to play invalid audio.
    """
    await asyncio.sleep(0.3)
    return {"audio_base64": "", "format": "mp3", "mock": True}
