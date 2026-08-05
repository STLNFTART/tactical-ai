"""Hugging Face Inference Providers — OpenAI-compatible chat + embeddings."""

from __future__ import annotations

import os
from pathlib import Path
from typing import Any, Dict, List, Optional

import httpx

HF_ROUTER_URL = "https://router.huggingface.co/v1/chat/completions"

# Verified working on dontelightfoot account (Jul 2026)
DEFAULT_CHAT_MODEL = "meta-llama/Llama-3.1-8B-Instruct"
FALLBACK_CHAT_MODELS = [
    "meta-llama/Llama-3.1-8B-Instruct",
    "moonshotai/Kimi-K2-Instruct-0905",
    "openai/gpt-oss-120b",
    "deepseek-ai/DeepSeek-R1",
]
DEFAULT_EMBED_MODEL = "sentence-transformers/all-MiniLM-L6-v2"

_cached_model: Optional[str] = None


def load_hf_token() -> Optional[str]:
    token = os.getenv("HF_TOKEN") or os.getenv("HUGGINGFACE_API_KEY")
    if token:
        return token
    for env_path in [
        Path(__file__).resolve().parents[2] / ".env",
        Path.home() / ".config" / "huggingface" / "token",
    ]:
        if not env_path.exists():
            continue
        text = env_path.read_text(encoding="utf-8")
        for line in text.splitlines():
            if line.startswith(("HF_TOKEN=", "HUGGINGFACE_API_KEY=")):
                val = line.split("=", 1)[1].strip()
                if val:
                    return val
        if env_path.name == "token":
            return text.strip()
    return None


def _auth_headers(token: str) -> Dict[str, str]:
    return {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}


def _model_candidates(preferred: Optional[str] = None) -> List[str]:
    global _cached_model
    models: List[str] = []
    if _cached_model:
        models.append(_cached_model)
    if preferred:
        models.append(preferred)
    env_model = os.getenv("HF_CHAT_MODEL")
    if env_model:
        models.append(env_model)
    models.append(DEFAULT_CHAT_MODEL)
    for m in FALLBACK_CHAT_MODELS:
        models.append(m)
    return list(dict.fromkeys(models))


async def hf_whoami(token: Optional[str] = None) -> Dict[str, Any]:
    token = token or load_hf_token()
    if not token:
        return {"authenticated": False, "error": "No HF token"}
    async with httpx.AsyncClient(timeout=15.0) as client:
        resp = await client.get(
            "https://huggingface.co/api/whoami-v2",
            headers=_auth_headers(token),
        )
        if resp.status_code != 200:
            return {"authenticated": False, "status": resp.status_code}
        data = resp.json()
        return {
            "authenticated": True,
            "name": data.get("name") or data.get("fullname"),
            "orgs": [o.get("name") for o in data.get("orgs", [])],
            "type": data.get("type"),
        }


async def discover_working_model(token: Optional[str] = None) -> Optional[str]:
    """Probe router and cache first model that returns 200."""
    global _cached_model
    token = token or load_hf_token()
    if not token:
        return None
    probe = {
        "messages": [{"role": "user", "content": "ping"}],
        "max_tokens": 4,
        "stream": False,
    }
    async with httpx.AsyncClient(timeout=45.0) as client:
        for model_id in _model_candidates():
            try:
                resp = await client.post(
                    HF_ROUTER_URL,
                    headers=_auth_headers(token),
                    json={**probe, "model": model_id},
                )
                if resp.status_code == 200:
                    _cached_model = model_id
                    return model_id
            except Exception:
                continue
    return None


async def hf_chat_completion(
    messages: List[Dict[str, str]],
    *,
    model: Optional[str] = None,
    max_tokens: int = 1024,
    temperature: float = 0.7,
    token: Optional[str] = None,
) -> Dict[str, Any]:
    """OpenAI-compatible chat via HF Inference Providers router."""
    global _cached_model
    token = token or load_hf_token()
    if not token:
        raise RuntimeError("HF_TOKEN not configured")

    payload_base = {
        "messages": messages,
        "max_tokens": max_tokens,
        "temperature": temperature,
        "stream": False,
    }

    errors: List[str] = []
    # Prefer cached model first; short timeout so chat never hangs for minutes
    candidates = _model_candidates(model)
    if _cached_model and _cached_model in candidates:
        candidates = [_cached_model] + [c for c in candidates if c != _cached_model]
    # Cap retries — one primary + one fallback max for interactive chat
    candidates = candidates[:2]

    async with httpx.AsyncClient(timeout=35.0) as client:
        for model_id in candidates:
            try:
                resp = await client.post(
                    HF_ROUTER_URL,
                    headers=_auth_headers(token),
                    json={**payload_base, "model": model_id},
                )
                if resp.status_code != 200:
                    body = resp.text[:300]
                    errors.append(f"{model_id}: HTTP {resp.status_code} — {body}")
                    continue
                data = resp.json()
                text = data["choices"][0]["message"]["content"]
                _cached_model = model_id
                return {
                    "text": text.strip(),
                    "model": data.get("model", model_id),
                    "provider": "huggingface-router",
                }
            except Exception as e:
                errors.append(f"{model_id}: {e}")

    raise RuntimeError("HF chat failed: " + "; ".join(errors[-3:] if errors else ["no candidates"]))


async def hf_text_generation(
    prompt: str,
    *,
    model: Optional[str] = None,
    max_new_tokens: int = 1024,
    temperature: float = 0.7,
    token: Optional[str] = None,
) -> Dict[str, Any]:
    return await hf_chat_completion(
        [
            {"role": "system", "content": "You are a helpful scientific assistant."},
            {"role": "user", "content": prompt},
        ],
        model=model,
        max_tokens=max_new_tokens,
        temperature=temperature,
        token=token,
    )


async def hf_embeddings(
    texts: List[str],
    *,
    model: Optional[str] = None,
    token: Optional[str] = None,
) -> Dict[str, Any]:
    token = token or load_hf_token()
    if not token:
        raise RuntimeError("HF_TOKEN not configured")
    model_id = model or os.getenv("HF_EMBED_MODEL", DEFAULT_EMBED_MODEL)
    url = f"https://api-inference.huggingface.co/models/{model_id}"
    async with httpx.AsyncClient(timeout=60.0) as client:
        resp = await client.post(
            url,
            headers=_auth_headers(token),
            json={"inputs": texts, "options": {"wait_for_model": True}},
        )
        resp.raise_for_status()
        return {"model": model_id, "vectors": resp.json(), "count": len(texts)}


def semantic_distance(a: List[float], b: List[float]) -> float:
    import math
    dot = sum(x * y for x, y in zip(a, b))
    na = math.sqrt(sum(x * x for x in a)) or 1e-9
    nb = math.sqrt(sum(x * x for x in b)) or 1e-9
    return 1.0 - dot / (na * nb)


def get_active_model() -> str:
    return _cached_model or os.getenv("HF_CHAT_MODEL", DEFAULT_CHAT_MODEL)