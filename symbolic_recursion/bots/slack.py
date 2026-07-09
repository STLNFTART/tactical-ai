"""
Slack bot — Events API + slash commands via FastAPI routes.

Env:
  SLACK_BOT_TOKEN       xoxb-...
  SLACK_SIGNING_SECRET  from Slack app settings

Mount on existing server or run standalone:
  POST /api/slack/events
  POST /api/slack/commands
"""

from __future__ import annotations

import hashlib
import hmac
import json
import os
import time
from typing import Any, Dict, Optional

import httpx
from fastapi import APIRouter, HTTPException, Request

from .common import BotAgent, HELP_TEXT

router = APIRouter(prefix="/api/slack", tags=["slack"])
_agent = BotAgent()


def _signing_secret() -> str:
    return os.getenv("SLACK_SIGNING_SECRET", "")


def _bot_token() -> str:
    return os.getenv("SLACK_BOT_TOKEN", "")


def verify_slack_signature(request_body: bytes, timestamp: str, signature: str) -> bool:
    secret = _signing_secret()
    if not secret:
        return False
    if abs(time.time() - int(timestamp)) > 60 * 5:
        return False
    base = f"v0:{timestamp}:{request_body.decode('utf-8')}"
    digest = "v0=" + hmac.new(secret.encode(), base.encode(), hashlib.sha256).hexdigest()
    return hmac.compare_digest(digest, signature)


async def _slack_post(method: str, payload: Dict[str, Any]) -> Dict[str, Any]:
    token = _bot_token()
    if not token:
        raise HTTPException(503, "SLACK_BOT_TOKEN not configured")
    async with httpx.AsyncClient(timeout=30.0) as client:
        resp = await client.post(
            f"https://slack.com/api/{method}",
            headers={"Authorization": f"Bearer {token}"},
            json=payload,
        )
        return resp.json()


@router.post("/events")
async def slack_events(request: Request) -> Dict[str, Any]:
    body = await request.body()
    ts = request.headers.get("X-Slack-Request-Timestamp", "")
    sig = request.headers.get("X-Slack-Signature", "")
    if _signing_secret() and not verify_slack_signature(body, ts, sig):
        raise HTTPException(401, "Invalid Slack signature")

    data = json.loads(body)
    if data.get("type") == "url_verification":
        return {"challenge": data.get("challenge", "")}

    event = data.get("event", {})
    if event.get("type") != "message" or event.get("subtype"):
        return {"ok": True}
    if event.get("bot_id"):
        return {"ok": True}

    channel = event.get("channel", "")
    user = event.get("user", "")
    text = event.get("text", "")
    thread_ts = event.get("thread_ts") or event.get("ts")

    reply = await _agent.handle("slack", user, text, channel)
    await _slack_post(
        "chat.postMessage",
        {"channel": channel, "text": reply, "thread_ts": thread_ts},
    )
    return {"ok": True}


@router.post("/commands")
async def slack_commands(request: Request) -> Dict[str, Any]:
    body = await request.body()
    ts = request.headers.get("X-Slack-Request-Timestamp", "")
    sig = request.headers.get("X-Slack-Signature", "")
    if _signing_secret() and not verify_slack_signature(body, ts, sig):
        raise HTTPException(401, "Invalid Slack signature")

    from urllib.parse import parse_qs

    form = parse_qs(body.decode(), keep_blank_values=True)
    command = form.get("command", [""])[0]
    text = form.get("text", [""])[0]
    user = form.get("user_id", [""])[0]
    channel = form.get("channel_id", [""])[0]

    full = f"{command} {text}".strip()
    if command == "/src-help":
        return {"response_type": "ephemeral", "text": HELP_TEXT}

    reply = await _agent.handle("slack", user, full, channel)
    return {"response_type": "in_channel", "text": reply}