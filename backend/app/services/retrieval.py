"""
BhoomiAI — Retrieval Service
---------------------------------
A deliberately lightweight RAG layer for the prototype stage.

Why not a full vector DB for a 3-day prototype?
  - The brief explicitly allows "RAG OR strict prompt guardrails" — we use both,
    but proportionate to prototype scope: keyword/fuzzy retrieval over a small,
    hand-curated knowledge base, with a clear upgrade path documented in the README
    (swap this module for Amazon Bedrock Knowledge Bases + OpenSearch Serverless
    with zero changes to the calling code, since the interface stays the same).

This module's only job: given a farmer's free-text symptom description, return the
most relevant knowledge base entries (or none, honestly) so the LLM prompt is
grounded in real reference data instead of guessing from parametric memory.
"""

from __future__ import annotations
from app.prompts.farming_prompts import FARMING_KNOWLEDGE_BASE


def _normalise(text: str) -> str:
    return text.lower().strip()


def retrieve_relevant_knowledge(query: str, crop_name: str | None = None, top_k: int = 2) -> str:
    """
    Returns a formatted string of the top_k most relevant KB entries for the prompt,
    or an explicit "NO_MATCH_FOUND" marker the LLM is instructed to treat as a signal
    to lower confidence rather than invent an answer.
    """
    query_norm = _normalise(query)
    scored = []

    for entry in FARMING_KNOWLEDGE_BASE:
        score = 0
        for symptom in entry["symptoms"]:
            if _normalise(symptom) in query_norm:
                score += 2
        if crop_name and _normalise(entry["crop"]) == _normalise(crop_name):
            score += 1
        elif entry["crop"] == "general":
            score += 0.5
        if score > 0:
            scored.append((score, entry))

    if not scored:
        return "NO_MATCH_FOUND — no knowledge base entry matched these symptoms. Treat with caution and lower confidence."

    scored.sort(key=lambda pair: pair[0], reverse=True)
    top_entries = [entry for _, entry in scored[:top_k]]

    formatted = []
    for entry in top_entries:
        formatted.append(
            f"- [{entry['id']}] Crop: {entry['crop']} | "
            f"Diagnosis: {entry['diagnosis']} | "
            f"Organic remedy: {entry['organic_remedy']} | "
            f"Avoid: {entry['avoid']}"
        )
    return "\n".join(formatted)
