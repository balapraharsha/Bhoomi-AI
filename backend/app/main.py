"""
BhoomiAI — FastAPI Application Entrypoint
-------------------------------------------------
Run locally:
    cd backend
    pip install -r requirements.txt
    uvicorn app.main:app --reload --port 8000

Run with real AWS:
    export AWS_ACCESS_KEY_ID=...
    export AWS_SECRET_ACCESS_KEY=...
    export AWS_REGION=ap-south-1
    export BHOOMIAI_MOCK_MODE=false
    uvicorn app.main:app --reload --port 8000
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routes.voice_routes import router as voice_router

app = FastAPI(
    title="BhoomiAI API",
    description="Voice-based natural farming consultant — Connecting Dreams Foundation assignment",
    version="1.0.0",
)

# CORS: open for prototype/demo purposes. Production would restrict to the
# deployed frontend's exact origin.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(voice_router)


@app.get("/")
async def root():
    return {
        "service": "BhoomiAI API",
        "status": "running",
        "docs": "/docs",
    }
