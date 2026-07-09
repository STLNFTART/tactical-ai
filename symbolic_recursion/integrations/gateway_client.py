"""Client for State Sync & Physics Compute Gateway."""

from __future__ import annotations

import os
from typing import Any, Dict, Optional

import httpx


class GatewayClient:
    """Proxies heavy compute to the existing physics gateway (port 3000)."""

    def __init__(
        self,
        base_url: str | None = None,
        token: str | None = None,
    ):
        self.base_url = (base_url or os.getenv("GATEWAY_URL", "http://localhost:3000")).rstrip("/")
        self.token = token or os.getenv(
            "GATEWAY_TOKEN",
            "pilot-console-primary-jwt-fallback-x992z",
        )

    def _headers(self) -> Dict[str, str]:
        return {"Authorization": f"Bearer {self.token}", "Content-Type": "application/json"}

    async def health(self) -> Dict[str, Any]:
        async with httpx.AsyncClient(timeout=10.0) as client:
            resp = await client.get(f"{self.base_url}/v1/health")
            resp.raise_for_status()
            return resp.json()

    async def constants(self) -> Dict[str, Any]:
        async with httpx.AsyncClient(timeout=10.0) as client:
            resp = await client.get(f"{self.base_url}/v1/system/constants")
            resp.raise_for_status()
            return resp.json()

    async def compute_psi(self, t: float = 3.5, x0: float = 150.0) -> Dict[str, Any]:
        async with httpx.AsyncClient(timeout=15.0) as client:
            resp = await client.post(
                f"{self.base_url}/api/compute/psi",
                headers=self._headers(),
                json={"t": t, "x0": x0},
            )
            resp.raise_for_status()
            return resp.json()

    async def compute_rpo(self, n: int = 30, x_init: float = 120.0) -> Dict[str, Any]:
        async with httpx.AsyncClient(timeout=15.0) as client:
            resp = await client.post(
                f"{self.base_url}/api/compute/rpo",
                headers=self._headers(),
                json={"n": n, "x_init": x_init},
            )
            resp.raise_for_status()
            return resp.json()

    async def compute_src(
        self,
        q_values: list[float],
        *,
        a: float = 1.0,
        b: float = 0.091,
        mu: float = 0.16905,
        dt: float = 3600.0,
    ) -> Dict[str, Any]:
        async with httpx.AsyncClient(timeout=30.0) as client:
            resp = await client.post(
                f"{self.base_url}/api/compute/src",
                headers=self._headers(),
                json={"q_values": q_values, "a": a, "b": b, "mu": mu, "dt": dt},
            )
            resp.raise_for_status()
            return resp.json()

    async def stk_simulate(
        self,
        *,
        steps: int = 5000,
        dt: float = 0.05,
        mu: float = 0.16905,
    ) -> Optional[Dict[str, Any]]:
        try:
            async with httpx.AsyncClient(timeout=60.0) as client:
                resp = await client.post(
                    f"{self.base_url}/api/physics/stk/simulate",
                    json={"steps": steps, "dt": dt, "mu": mu},
                )
                resp.raise_for_status()
                return resp.json()
        except Exception:
            return None