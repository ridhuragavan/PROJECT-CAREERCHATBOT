from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from app.core import youtube, ai
import json
import asyncio

router = APIRouter()

# Request models
class SearchRequest(BaseModel):
    query: str
    lang: str = "en"

class SummarizeRequest(BaseModel):
    url: str

class SummarizeResponse(BaseModel):
    topic: str
    subtopics: list
    points: list

# -----------------------------
# Search videos endpoint
# -----------------------------
@router.post("/search")
async def search_videos(request: SearchRequest):
    candidates = youtube.search_videos(request.query, lang=request.lang)[:8]
    ranked = ai.rank_videos(request.query, candidates)
    return {"results": ranked}

# -----------------------------
# Streaming summarize video endpoint
# -----------------------------
@router.post("/summarize/stream")
async def summarize_video_stream(request: SummarizeRequest):
    async def event_generator(url: str):
        """Async generator to yield streaming summary pieces"""
        summary_chunks = ai.summarize_video_stream(url)  # yields strings
        try:
            async for chunk in summary_chunks:
                yield f"data: {chunk}\n\n"
                await asyncio.sleep(0.01)
        except Exception as e:
            yield f"data: Error: {str(e)}\n\n"

    return StreamingResponse(event_generator(request.url), media_type="text/event-stream")

# -----------------------------
# Standard summarize endpoint
# -----------------------------
@router.post("/summarize", response_model=SummarizeResponse)
async def summarize_video(request: SummarizeRequest):
    summary = ai.summarize_video(request.url)
    if not isinstance(summary, dict):
        raise HTTPException(status_code=500, detail="AI summarization failed")
    safe_summary = {
        "topic": summary.get("topic", "No topic found"),
        "subtopics": summary.get("subtopics", []),
        "points": summary.get("points", [])
    }
    return safe_summary
