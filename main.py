from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import httpx
import os

app = FastAPI(
    title="HERAT AI Server",
    description="Official HERAT AI Backend",
    version="1.0.0"
)

class ChatRequest(BaseModel):
    messages: list
    model: str = "qwen2.5:7b"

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
    raise HTTPException(
        status_code=503,
        detail="Cloud AI engine is not configured yet"
    )
