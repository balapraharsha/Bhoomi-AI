"""
BhoomiAI — Configuration
----------------------------
Centralised settings for AWS services and app behaviour.
All AWS credentials are read from environment variables — NEVER hardcode keys.

Required environment variables (see .env.example):
    AWS_ACCESS_KEY_ID
    AWS_SECRET_ACCESS_KEY
    AWS_REGION                  (e.g. "ap-south-1" — Mumbai, lowest latency for India)
    BEDROCK_MODEL_ID            (e.g. "anthropic.claude-3-5-sonnet-20241022-v2:0")
    S3_AUDIO_BUCKET             (bucket for temporary audio clips used by Transcribe)
    DYNAMODB_TABLE_FARMERS      (farmer profile + crop history store)
    DYNAMODB_TABLE_CONVERSATIONS
    OPENWEATHER_API_KEY         (fallback weather provider; AWS has no native weather API)
"""

import os
from dataclasses import dataclass


@dataclass(frozen=True)
class Settings:
    aws_region: str = os.getenv("AWS_REGION", "ap-south-1")
    aws_access_key_id: str = os.getenv("AWS_ACCESS_KEY_ID", "")
    aws_secret_access_key: str = os.getenv("AWS_SECRET_ACCESS_KEY", "")

    # Bedrock — used for the reasoning/diagnosis/translation brain
    bedrock_model_id: str = os.getenv(
        "BEDROCK_MODEL_ID", "anthropic.claude-3-5-sonnet-20241022-v2:0"
    )

    # S3 — scratch space for audio uploaded before Transcribe can read it
    s3_audio_bucket: str = os.getenv("S3_AUDIO_BUCKET", "bhoomiai-audio-scratch")

    # DynamoDB — lightweight persistence, no RDS needed for a prototype
    table_farmers: str = os.getenv("DYNAMODB_TABLE_FARMERS", "BhoomiAI_Farmers")
    table_conversations: str = os.getenv(
        "DYNAMODB_TABLE_CONVERSATIONS", "BhoomiAI_Conversations"
    )

    # Transcribe / Polly language settings
    transcribe_language_options: tuple = ("hi-IN", "en-IN")
    polly_voice_id: str = os.getenv("POLLY_VOICE_ID", "Kajal")  # Hindi-English neural voice
    polly_engine: str = "neural"

    # Weather fallback (AWS has no first-party weather API)
    openweather_api_key: str = os.getenv("OPENWEATHER_API_KEY", "")

    # App behaviour
    max_audio_seconds: int = 30
    enable_mock_mode: bool = os.getenv("BHOOMIAI_MOCK_MODE", "true").lower() == "true"


settings = Settings()
