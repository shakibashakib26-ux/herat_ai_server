from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import httpx
import os

app = FastAPI(
    title="HERAT AI Server",
    description="Official HERAT AI Backend",
    version="2.0.0"
)

GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"
MODEL = "openai/gpt-oss-20b"

class ChatRequest(BaseModel):
    messages: list
    model: str = MODEL

@app.get("/")
async def home():
    return {
        "name": "HERAT AI",
        "creator": "Horyahekmat",
        "status": "running"
    }

@app.get("/health")
async def health():
    return {"status": "healthy"}

@app.post("/chat")
async def chat(request: ChatRequest):

    api_key = os.getenv("GROQ_API_KEY")

    if not api_key:
        raise HTTPException(
            status_code=500,
            detail="AI key is not configured"
        )

    messages = [
        {
            "role": "system",
            "content": (
                "You are HERAT AI, a helpful multilingual AI assistant "
                "created by Horyahekmat. "
                "Respond in the user's language. "
                "Be friendly, accurate and respectful."
            )
        }
    ]

    messages.extend(request.messages)

    try:
        async with httpx.AsyncClient(timeout=120) as client:
            response = await client.post(
                GROQ_URL,
                headers={
                    "Authorization": f"Bearer {api_key}",
                    "Content-Type": "application/json"
                },
                json={
                    "model": MODEL,
                    "messages": messages,
                    "temperature": 0.7,
                    "max_tokens": 2048
                }
            )

        if response.status_code != 200:
            raise HTTPException(
                status_code=502,
                detail="AI provider returned an error"
            )

        result = response.json()
        answer = result["choices"][0]["message"]["content"]

        return {
            "message": {
                "role": "assistant",
                "content": answer
            }
        }

    except httpx.RequestError:
        raise HTTPException(
            status_code=503,
            detail="AI connection failed"
        )

