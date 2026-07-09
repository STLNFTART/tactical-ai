"""
Telegram bot — long-polling mode.

Set TELEGRAM_BOT_TOKEN in .env, then:
    python -m symbolic_recursion.bots.telegram
"""

from __future__ import annotations

import asyncio
import os
from pathlib import Path

import httpx

from .common import BotAgent

API = "https://api.telegram.org/bot{token}/{method}"


def _load_token() -> str:
    token = os.getenv("TELEGRAM_BOT_TOKEN", "")
    if token:
        return token
    env_path = Path(__file__).resolve().parents[2] / ".env"
    if env_path.exists():
        for line in env_path.read_text(encoding="utf-8").splitlines():
            if line.startswith("TELEGRAM_BOT_TOKEN="):
                return line.split("=", 1)[1].strip()
    return ""


async def _send(client: httpx.AsyncClient, token: str, chat_id: int, text: str) -> None:
    # Telegram hard limit 4096
    chunk_size = 4000
    for i in range(0, len(text), chunk_size):
        chunk = text[i : i + chunk_size]
        await client.post(
            API.format(token=token, method="sendMessage"),
            json={"chat_id": chat_id, "text": chunk, "parse_mode": "Markdown"},
        )


async def run_polling() -> None:
    token = _load_token()
    if not token:
        raise SystemExit("TELEGRAM_BOT_TOKEN not set in .env")

    agent = BotAgent()
    offset = 0
    print("SRC Telegram bot polling…")

    async with httpx.AsyncClient(timeout=60.0) as client:
        await client.post(API.format(token=token, method="deleteWebhook"))
        while True:
            try:
                resp = await client.get(
                    API.format(token=token, method="getUpdates"),
                    params={"offset": offset, "timeout": 30},
                )
                resp.raise_for_status()
                for update in resp.json().get("result", []):
                    offset = update["update_id"] + 1
                    msg = update.get("message") or update.get("edited_message")
                    if not msg or "text" not in msg:
                        continue
                    chat_id = msg["chat"]["id"]
                    user_id = str(msg["from"]["id"])
                    text = msg["text"]
                    try:
                        await client.post(
                            API.format(token=token, method="sendChatAction"),
                            json={"chat_id": chat_id, "action": "typing"},
                        )
                        reply = await agent.handle("telegram", user_id, text, str(chat_id))
                    except Exception as e:
                        reply = f"Kernel error: {e}"
                    try:
                        await _send(client, token, chat_id, reply)
                    except Exception:
                        await _send(client, token, chat_id, reply.replace("*", "").replace("_", ""))
            except httpx.HTTPError as e:
                print(f"Telegram poll error: {e}")
                await asyncio.sleep(5)


def main() -> None:
    asyncio.run(run_polling())


if __name__ == "__main__":
    main()