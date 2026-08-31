"""FastAPI application entry point for AI-program."""

from __future__ import annotations

from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from . import __version__
from .assistant import assistant

STATIC_DIR = Path(__file__).parent / "static"

app = FastAPI(title="AI-program", version=__version__)


class ChatRequest(BaseModel):
    message: str = Field(..., description="The user's message to the assistant.")


class ChatResponse(BaseModel):
    intent: str
    reply: str


@app.get("/api/health")
def health() -> dict[str, str]:
    """Liveness probe used by the environment start check."""
    return {"status": "ok", "version": __version__}


@app.post("/api/chat", response_model=ChatResponse)
def chat(request: ChatRequest) -> ChatResponse:
    """Handle a single chat turn with the rule-based assistant."""
    result = assistant.handle(request.message)
    return ChatResponse(intent=result.intent, reply=result.reply)


@app.get("/")
def index() -> FileResponse:
    """Serve the single-page chat UI."""
    return FileResponse(STATIC_DIR / "index.html")


app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")
