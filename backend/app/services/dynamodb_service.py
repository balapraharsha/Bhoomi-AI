"""
BhoomiAI — Persistence Service (Amazon DynamoDB)
--------------------------------------------------------
Lightweight, schema-flexible storage — appropriate for a prototype where
farmer profiles and conversation history don't need relational structure.

Two tables (see config.py for names):
  BhoomiAI_Farmers        — partition key: farmer_id
      { farmer_id, region, last_crop, preferred_language, created_at }
  BhoomiAI_Conversations  — partition key: farmer_id, sort key: timestamp
      { farmer_id, timestamp, query_text, response_category, confidence }

This "Seed Memory" pattern (remembering last season's crop) is what lets the
education/seed-guidance flow give continuity advice like "you grew tomato
last season, rotate to a legume this time" instead of treating every
conversation as a stranger.
"""

import asyncio
import time
import boto3
from botocore.exceptions import ClientError

from app.config import settings


def _get_dynamodb_resource():
    session = boto3.Session(
        aws_access_key_id=settings.aws_access_key_id or None,
        aws_secret_access_key=settings.aws_secret_access_key or None,
        region_name=settings.aws_region,
    )
    return session.resource("dynamodb")


async def get_farmer_profile(farmer_id: str) -> dict | None:
    if settings.enable_mock_mode or not settings.aws_access_key_id:
        return await _mock_get_profile(farmer_id)

    dynamodb = _get_dynamodb_resource()
    table = dynamodb.Table(settings.table_farmers)
    try:
        response = table.get_item(Key={"farmer_id": farmer_id})
        return response.get("Item")
    except ClientError:
        return None


async def upsert_farmer_profile(farmer_id: str, region: str, last_crop: str) -> bool:
    if settings.enable_mock_mode or not settings.aws_access_key_id:
        await asyncio.sleep(0.1)
        return True

    dynamodb = _get_dynamodb_resource()
    table = dynamodb.Table(settings.table_farmers)
    try:
        table.put_item(
            Item={
                "farmer_id": farmer_id,
                "region": region,
                "last_crop": last_crop,
                "updated_at": int(time.time()),
            }
        )
        return True
    except ClientError:
        return False


async def log_conversation(farmer_id: str, query_text: str, category: str, confidence: float) -> bool:
    if settings.enable_mock_mode or not settings.aws_access_key_id:
        await asyncio.sleep(0.05)
        return True

    dynamodb = _get_dynamodb_resource()
    table = dynamodb.Table(settings.table_conversations)
    try:
        table.put_item(
            Item={
                "farmer_id": farmer_id,
                "timestamp": int(time.time() * 1000),
                "query_text": query_text,
                "response_category": category,
                "confidence": str(confidence),
            }
        )
        return True
    except ClientError:
        return False


async def _mock_get_profile(farmer_id: str) -> dict:
    await asyncio.sleep(0.1)
    return {
        "farmer_id": farmer_id,
        "region": "Haryana",
        "last_crop": "tomato",
        "updated_at": int(time.time()),
    }
