"""
api.py - the web API that the Next.js frontend talks to (FastAPI).

Endpoints:
  GET  /api/health          -> {"status": "ok"}
  GET  /api/modes           -> the 6 modes for the home page
  POST /api/verify          -> runs a full check, returns VerifyResult (waits until done)
  POST /api/verify/stream   -> same check, but sends live progress as Server-Sent Events

Server-Sent Events (SSE) is a simple format for sending many small messages over
one HTTP response. Each message looks like:
  event: finding
  data: {...json...}
  (blank line)

Run:   uvicorn api:app --reload --port 8000
Docs:  http://localhost:8000/docs   (FastAPI builds this page for you)
"""
import json
import logging
from typing import Iterator

from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, StreamingResponse
from starlette.concurrency import run_in_threadpool

import config
import graph
import modes
from schemas import VerifyRequest, VerifyResult

logger = logging.getLogger("evidenceiq")

app = FastAPI(
    title="EvidenceIQ API",
    description="Multi-agent fact verification with Gemini + Google Search grounding.",
    version="1.0.0",
)

# CORS: browsers block a website from calling an API on another address unless the API allows it.
app.add_middleware(
    CORSMiddleware,
    allow_origins=config.ALLOWED_ORIGINS,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)


@app.exception_handler(RequestValidationError)
async def validation_error_handler(request: Request, exc: RequestValidationError) -> JSONResponse:
    """Turn Pydantic's detailed errors into one short message, returned as 400."""
    first = exc.errors()[0] if exc.errors() else {}
    message = str(first.get("msg", "Invalid request")).removeprefix("Value error, ")
    return JSONResponse(status_code=400, content={"detail": message})


@app.exception_handler(Exception)
async def unexpected_error_handler(request: Request, exc: Exception) -> JSONResponse:
    """Log the real error on the server, but never send a stack trace to the browser."""
    logger.exception("Unexpected error")
    return JSONResponse(status_code=500, content={"detail": "Something went wrong on the server."})


def _check_ready(req: VerifyRequest) -> None:
    if req.mode not in modes.MODES:
        raise HTTPException(status_code=400, detail=f"Unknown mode '{req.mode}'.")
    if not config.GEMINI_API_KEY:
        raise HTTPException(status_code=500, detail="Server is missing GEMINI_API_KEY.")


@app.get("/api/health")
def health() -> dict:
    return {"status": "ok"}


@app.get("/api/modes")
def list_modes() -> list[dict]:
    return modes.public_modes()


@app.post("/api/verify", response_model=VerifyResult)
async def verify(req: VerifyRequest) -> dict:
    _check_ready(req)
    # The graph is normal (blocking) Python code, so run it in a worker thread
    # to keep the server free to answer other requests meanwhile.
    return await run_in_threadpool(graph.run_verification, req.claim, req.mode)


def _sse(event: str, data: dict) -> str:
    return f"event: {event}\ndata: {json.dumps(data, ensure_ascii=False)}\n\n"


def _event_stream(claim: str, mode: str) -> Iterator[str]:
    try:
        for event, data in graph.stream_verification(claim, mode):
            if event == "result":
                data = VerifyResult.model_validate(data).model_dump()
            yield _sse(event, data)
    except Exception:
        logger.exception("Stream failed")
        yield _sse("error", {"message": "The check failed on the server. Please try again."})


@app.post("/api/verify/stream")
def verify_stream(req: VerifyRequest) -> StreamingResponse:
    _check_ready(req)
    # A plain (sync) generator is run in a thread by Starlette, so blocking Gemini calls are fine.
    return StreamingResponse(
        _event_stream(req.claim, req.mode),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )
