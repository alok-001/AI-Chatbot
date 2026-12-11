import json
import logging
import os
import secrets
from typing import Annotated

from dotenv import load_dotenv
from fastapi import Depends, FastAPI, Header, HTTPException
from openai import APIError, OpenAI
from pydantic import BaseModel, Field

from tools import FUNCTION_NAME_TO_FUNCTION_MAP, TOOLS

load_dotenv()

app = FastAPI(title="AI Assistant API")
logger = logging.getLogger(__name__)

MAX_STEPS = 5
SYSTEM_MESSAGE = "Act as a funny and witty AI assistant and answer in 20 words or less."


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=4000)


class ChatResponse(BaseModel):
    reply: str


def verify_api_key(
    api_key: Annotated[str | None, Header(alias="X-API-Key")] = None,
) -> None:
    expected_api_key = os.getenv("APP_API_KEY")
    if not expected_api_key:
        raise HTTPException(status_code=503, detail="The API is not configured.")
    if api_key is None or not secrets.compare_digest(api_key, expected_api_key):
        raise HTTPException(status_code=401, detail="Invalid or missing API key.")


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/chat", response_model=ChatResponse, dependencies=[Depends(verify_api_key)])
def chat(request: ChatRequest) -> ChatResponse:
    api_key = os.getenv("API_KEY")
    model = os.getenv("MODEL")
    if not api_key or not model:
        raise HTTPException(status_code=503, detail="The AI provider is not configured.")

    client = OpenAI(
        base_url=os.getenv("BASE_URL") or None,
        api_key=api_key,
    )
    messages = [
        {"role": "system", "content": SYSTEM_MESSAGE},
        {"role": "user", "content": request.message},
    ]

    try:
        for _ in range(MAX_STEPS):
            response = client.chat.completions.create(
                model=model,
                messages=messages,
                tools=TOOLS,
            )
            message = response.choices[0].message
            if not message.tool_calls:
                if message.content is None:
                    raise HTTPException(
                        status_code=502,
                        detail="The AI provider returned an empty response.",
                    )
                return ChatResponse(reply=message.content)

            messages.append(message)
            for tool_call in message.tool_calls:
                function = FUNCTION_NAME_TO_FUNCTION_MAP.get(
                    tool_call.function.name
                )
                if function is None:
                    raise HTTPException(
                        status_code=502,
                        detail="The AI provider requested an unsupported tool.",
                    )
                arguments = json.loads(tool_call.function.arguments or "{}")
                result = function(**arguments)
                messages.append(
                    {
                        "role": "tool",
                        "tool_call_id": tool_call.id,
                        "content": str(result),
                    }
                )
    except APIError as exc:
        logger.error(
            "AI provider request failed: %s (status_code=%s, request_id=%s)",
            type(exc).__name__,
            getattr(exc, "status_code", None),
            getattr(exc, "request_id", None),
        )
        raise HTTPException(
            status_code=502,
            detail="The AI provider request failed.",
        ) from exc

    raise HTTPException(
        status_code=502,
        detail="The assistant exceeded its tool-call limit.",
    )
