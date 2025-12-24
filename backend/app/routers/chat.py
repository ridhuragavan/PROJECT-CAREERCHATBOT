from fastapi import APIRouter, Request
from fastapi.responses import StreamingResponse
from app.core import ai
import asyncio

router = APIRouter()

@router.post("/reply/stream")
async def chat_reply_stream(request: Request):
    data = await request.json()
    prompt = data.get("prompt", "")

    async def event_generator():
        # Get AI reply (full text)
        reply = ai.generate_chat_reply(prompt).get("reply", "")

        # Ensure reply is a string
        if isinstance(reply, list):
            reply = " ".join(str(item) for item in reply)
        else:
            reply = str(reply)

        # Stream word by word
        for chunk in reply.split(" "):
            yield chunk + " "
            await asyncio.sleep(0.05)  # simulate typing delay

    return StreamingResponse(event_generator(), media_type="text/plain")
