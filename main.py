from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import httpx
import os

app = FastAPI(
    title="HERAT AI Server",
    description="HERAT AI Backend",
    version="3.0.0"
)

GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"

MODEL = "qwen/qwen3.8-27b"


class ChatRequest(BaseModel):
    messages: list
    model: str = MODEL


@app.get("/")
async def home():
    return {
        "name": "HERAT AI",
        "creator": "Horyahekmat",
        "version": "3.0.0",
        "status": "running"
    }


@app.get("/health")
async def health():
    return {
        "status": "healthy",
        "server": "HERAT AI"
    }


@app.post("/chat")
async def chat(request: ChatRequest):

    api_key = os.getenv("GROQ_API_KEY")

    if not api_key:
        raise HTTPException(
            status_code=500,
            detail="GROQ_API_KEY is not configured"
        )

    messages = [
        {
            "role": "system",
            "content": (
                "You are HERAT AI, a powerful multilingual AI assistant "
                "created by Horyahekmat. "
                "You support all languages. "
                "Always respond in the user's language. "
                "Understand Dari, Persian, Pashto and English. "
                "Be helpful, friendly, accurate and respectful. "
                "Give clear and useful answers."
            )
        }
    ]

    image_count = 0

    for item in request.messages:

        if not isinstance(item, dict):
            continue

        role = item.get("role", "user")

        if role not in ["user", "assistant"]:
            continue

        content = item.get("content", "")

        if not isinstance(content, str):
            content = str(content)

        images = item.get("images", [])

        if not isinstance(images, list):
            images = []

        if images:

            content_parts = [
                {
                    "type": "text",
                    "text": content
                }
            ]

            for img in images:

                if image_count >= 3:
                    break

                if not isinstance(img, str) or not img.strip():
                    continue

                img = img.strip()

                if img.startswith(("http://", "https://", "data:image/")):
                    image_url = img
                else:
                    image_url = (
                        f"data:image/jpeg;base64,{img}"
                    )

                content_parts.append({
                    "type": "image_url",
                    "image_url": {
                        "url": image_url
                    }
                })

                image_count += 1

            messages.append({
                "role": role,
                "content": content_parts
            })

        else:

            messages.append({
                "role": role,
                "content": content
            })

    print(f"HERAT AI IMAGE CHECK: received {image_count} images")

    if len(messages) == 1:
        raise HTTPException(
            status_code=400,
            detail="No valid messages provided"
        )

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
                    "max_completion_tokens": 2048
                }
            )

        if response.status_code != 200:

            if response.status_code == 429:
                raise HTTPException(
                    status_code=429,
                    detail="AI request limit reached. Try again later."
                )

            raise HTTPException(
                status_code=502,
                detail="AI provider error"
            )

        result = response.json()

        answer = result["choices"][0]["message"]["content"]

        if not answer:
            raise HTTPException(
                status_code=502,
                detail="AI returned an empty response"
            )

        return {
            "message": {
                "role": "assistant",
                "content": answer
            }
        }

    except httpx.TimeoutException:

        raise HTTPException(
            status_code=504,
            detail="AI response timed out"
        )

    except httpx.RequestError:

        raise HTTPException(
            status_code=503,
            detail="AI connection failed"
        )

    except (KeyError, IndexError, ValueError):

        raise HTTPException(
            status_code=502,
            detail="Invalid AI response"
        )
class ImageRequest(BaseModel):
    prompt: str


@app.post("/generate-image")
async def generate_image(request: ImageRequest):

    api_key = os.getenv("OPENAI_API_KEY")

    if not api_key:
        raise HTTPException(
            status_code=500,
            detail="OPENAI_API_KEY is not configured"
        )

    if not request.prompt.strip():
        raise HTTPException(
            status_code=400,
            detail="Image prompt is required"
        )

    try:
        async with httpx.AsyncClient(timeout=180) as client:

            response = await client.post(
                "https://api.openai.com/v1/images/generations",
                headers={
                    "Authorization": f"Bearer {api_key}",
                    "Content-Type": "application/json"
                },
                json={
                    "model": "gpt-image-2.5-flare",
                    "prompt": request.prompt,
                    "size": "1024x1024",
                    "quality": "low"
                }
            )

        if response.status_code != 200:
            raise HTTPException(
                status_code=502,
                detail="Image generation failed"
            )

        result = response.json()
        image_data = result["data"][0]["b64_json"]

        return {
            "status": "success",
            "image": f"data:image/png;base64,{image_data}"
        }

    except httpx.TimeoutException:
        raise HTTPException(
            status_code=504,
            detail="Image generation timed out"
        )

    except (KeyError, IndexError, ValueError):
        raise HTTPException(
            status_code=502,
            detail="Invalid image response"
        )
