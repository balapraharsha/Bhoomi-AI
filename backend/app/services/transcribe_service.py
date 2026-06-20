"""
BhoomiAI — Speech-to-Text Service (Amazon Transcribe)
-----------------------------------------------------------
Real AWS Transcribe integration. Transcribe does not accept raw audio over a
simple synchronous request — it needs the file in S3 first, then runs an async
job we poll. This module wraps that whole lifecycle behind one simple call:

    text = await transcribe_audio(audio_bytes, filename="clip.wav")

Flow:
  1. Upload audio bytes to the scratch S3 bucket.
  2. Start a Transcribe job with language identification across hi-IN / en-IN
     (Hinglish speakers code-switch mid-sentence, so we let Transcribe auto-detect
     rather than hardcoding one language).
  3. Poll job status (prototype-appropriate; production would use EventBridge +
     Transcribe completion events instead of polling).
  4. Fetch the transcript JSON result from the output S3 location and return text.
  5. Clean up the scratch S3 object.

If AWS credentials are not configured (e.g. running the demo without an AWS
account yet), this module transparently falls back to mock mode so the rest of
the app remains demoable — see config.enable_mock_mode.
"""

import asyncio
import json
import time
import uuid
import boto3
import requests

from app.config import settings


def _get_clients():
    session = boto3.Session(
        aws_access_key_id=settings.aws_access_key_id or None,
        aws_secret_access_key=settings.aws_secret_access_key or None,
        region_name=settings.aws_region,
    )
    return session.client("s3"), session.client("transcribe")


async def transcribe_audio(audio_bytes: bytes, filename: str = "clip.wav") -> dict:
    """
    Returns: {"text": str, "detected_language": str, "mock": bool}
    """
    if settings.enable_mock_mode or not settings.aws_access_key_id:
        return await _mock_transcribe(audio_bytes)

    s3, transcribe = _get_clients()
    job_name = f"bhoomiai-{uuid.uuid4().hex[:12]}"
    s3_key = f"scratch/{job_name}/{filename}"

    # 1. Upload audio to S3 scratch bucket
    s3.put_object(Bucket=settings.s3_audio_bucket, Key=s3_key, Body=audio_bytes)
    media_uri = f"s3://{settings.s3_audio_bucket}/{s3_key}"

    try:
        # 2. Start async transcription job with language ID across Hindi/English
        transcribe.start_transcription_job(
            TranscriptionJobName=job_name,
            Media={"MediaFileUri": media_uri},
            MediaFormat=filename.split(".")[-1] or "wav",
            IdentifyLanguage=True,
            LanguageOptions=list(settings.transcribe_language_options),
        )

        # 3. Poll for completion (prototype-appropriate; ~1-3s for short clips)
        for _ in range(30):
            status = transcribe.get_transcription_job(TranscriptionJobName=job_name)
            job_status = status["TranscriptionJob"]["TranscriptionJobStatus"]
            if job_status in ("COMPLETED", "FAILED"):
                break
            await asyncio.sleep(1)

        if job_status == "FAILED":
            raise RuntimeError(
                status["TranscriptionJob"].get("FailureReason", "Transcription failed")
            )

        # 4. Fetch transcript JSON from the result URL
        transcript_uri = status["TranscriptionJob"]["Transcript"]["TranscriptFileUri"]
        transcript_response = requests.get(transcript_uri, timeout=10)
        transcript_data = transcript_response.json()
        text = transcript_data["results"]["transcripts"][0]["transcript"]
        detected_language = status["TranscriptionJob"].get(
            "IdentifiedLanguageScore", {}
        )

        return {
            "text": text,
            "detected_language": status["TranscriptionJob"].get(
                "LanguageCode", "unknown"
            ),
            "mock": False,
        }
    finally:
        # 5. Clean up scratch object regardless of outcome
        try:
            s3.delete_object(Bucket=settings.s3_audio_bucket, Key=s3_key)
        except Exception:
            pass  # cleanup best-effort; not worth failing the request over


async def _mock_transcribe(audio_bytes: bytes) -> dict:
    """
    Mock mode for local/offline demoing when AWS credentials aren't configured yet.
    Returns a clearly-labelled placeholder so it's never mistaken for a real result.
    """
    await asyncio.sleep(0.6)  # simulate network latency for a realistic demo feel
    return {
        "text": "[MOCK MODE — connect AWS credentials for real transcription] Mere tamatar ke patte peele ho rahe hain",
        "detected_language": "hi-IN",
        "mock": True,
    }
