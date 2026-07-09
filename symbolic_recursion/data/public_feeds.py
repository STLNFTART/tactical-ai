"""
Public sensor data for Q(t) = DT + DP + DEM + DW.

Sources (no API key required):
  - Open-Meteo: temperature, pressure, wind
  - NOAA SWPC: planetary K-index (geomagnetic proxy for DEM)
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import List, Optional

import httpx
import numpy as np

from ..kernel import composite_q


@dataclass
class SensorSnapshot:
    timestamp: str
    dt_dev: float  # temperature deviation (°C from baseline)
    dp_dev: float  # pressure deviation (hPa from baseline)
    dem_dev: float  # geomagnetic deviation (Kp from quiet baseline)
    dw_dev: float  # wind deviation (m/s from baseline)
    q_t: float
    source: str = "public"


@dataclass
class PublicSensorFeed:
    """Fetch and normalize public environmental sensor streams."""

    latitude: float = 38.6270  # St. Louis default
    longitude: float = -90.1994
    temp_baseline: float = 20.0
    pressure_baseline: float = 1013.25
    wind_baseline: float = 5.0
    kp_baseline: float = 2.0
    history: List[SensorSnapshot] = field(default_factory=list)

    async def fetch_current(self, *, client: httpx.AsyncClient | None = None) -> SensorSnapshot:
        own = client is None
        if own:
            client = httpx.AsyncClient(timeout=15.0)
        try:
            try:
                weather = await self._fetch_open_meteo(client)
                kp = await self._fetch_kp_index(client)
                snap = self._build_snapshot(weather, kp)
            except Exception:
                snap = self._synthetic_series(1)[0]
            self.history.append(snap)
            if len(self.history) > 10_000:
                self.history = self.history[-5_000:]
            return snap
        finally:
            if own:
                await client.aclose()

    async def fetch_series(
        self,
        *,
        hours: int = 24,
        client: httpx.AsyncClient | None = None,
    ) -> List[SensorSnapshot]:
        own = client is None
        if own:
            client = httpx.AsyncClient(timeout=20.0)
        try:
            url = "https://api.open-meteo.com/v1/forecast"
            params = {
                "latitude": self.latitude,
                "longitude": self.longitude,
                "hourly": "temperature_2m,surface_pressure,wind_speed_10m",
                "past_hours": min(hours, 168),
                "forecast_hours": 0,
                "timezone": "UTC",
            }
            resp = await client.get(url, params=params)
            resp.raise_for_status()
            data = resp.json()["hourly"]
            kp = await self._fetch_kp_index(client)

            snaps: List[SensorSnapshot] = []
            for i, ts in enumerate(data["time"]):
                temp = float(data["temperature_2m"][i])
                pres = float(data["surface_pressure"][i])
                wind = float(data["wind_speed_10m"][i])
                snap = SensorSnapshot(
                    timestamp=ts,
                    dt_dev=temp - self.temp_baseline,
                    dp_dev=pres - self.pressure_baseline,
                    dem_dev=kp - self.kp_baseline,
                    dw_dev=wind - self.wind_baseline,
                    q_t=composite_q(
                        temp - self.temp_baseline,
                        pres - self.pressure_baseline,
                        kp - self.kp_baseline,
                        wind - self.wind_baseline,
                    ),
                    source="open-meteo+noaa",
                )
                snaps.append(snap)
            self.history.extend(snaps)
            return snaps
        except Exception:
            return self._synthetic_series(hours)
        finally:
            if own:
                await client.aclose()

    async def _fetch_open_meteo(self, client: httpx.AsyncClient) -> dict:
        url = "https://api.open-meteo.com/v1/forecast"
        params = {
            "latitude": self.latitude,
            "longitude": self.longitude,
            "current": "temperature_2m,surface_pressure,wind_speed_10m",
            "timezone": "UTC",
        }
        resp = await client.get(url, params=params)
        resp.raise_for_status()
        return resp.json()["current"]

    async def _fetch_kp_index(self, client: httpx.AsyncClient) -> float:
        """NOAA planetary K-index — public JSON feed."""
        try:
            url = "https://services.swpc.noaa.gov/products/noaa-planetary-k-index.json"
            resp = await client.get(url)
            resp.raise_for_status()
            rows = resp.json()
            if len(rows) < 2:
                return self.kp_baseline
            latest = rows[-1]
            return float(latest[1])
        except Exception:
            return self.kp_baseline

    def _build_snapshot(self, weather: dict, kp: float) -> SensorSnapshot:
        temp = float(weather.get("temperature_2m", self.temp_baseline))
        pres = float(weather.get("surface_pressure", self.pressure_baseline))
        wind = float(weather.get("wind_speed_10m", self.wind_baseline))
        dt_dev = temp - self.temp_baseline
        dp_dev = pres - self.pressure_baseline
        dem_dev = kp - self.kp_baseline
        dw_dev = wind - self.wind_baseline
        return SensorSnapshot(
            timestamp=weather.get("time", datetime.now(timezone.utc).isoformat()),
            dt_dev=dt_dev,
            dp_dev=dp_dev,
            dem_dev=dem_dev,
            dw_dev=dw_dev,
            q_t=composite_q(dt_dev, dp_dev, dem_dev, dw_dev),
            source="open-meteo+noaa",
        )

    def _synthetic_series(self, hours: int) -> List[SensorSnapshot]:
        """Deterministic fallback when network unavailable."""
        rng = np.random.default_rng(42)
        snaps: List[SensorSnapshot] = []
        for h in range(hours):
            dt_dev = 3.0 * math.sin(h * 0.26) + rng.normal(0, 0.3)
            dp_dev = 2.0 * math.cos(h * 0.18) + rng.normal(0, 0.5)
            dem_dev = 0.8 * math.sin(h * 0.41) + rng.normal(0, 0.2)
            dw_dev = 1.5 * math.cos(h * 0.33) + rng.normal(0, 0.4)
            snaps.append(
                SensorSnapshot(
                    timestamp=f"synthetic-{h:04d}",
                    dt_dev=dt_dev,
                    dp_dev=dp_dev,
                    dem_dev=dem_dev,
                    dw_dev=dw_dev,
                    q_t=composite_q(dt_dev, dp_dev, dem_dev, dw_dev),
                    source="synthetic",
                )
            )
        return snaps