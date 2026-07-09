"""In-memory store for phone + WiFi proximity survey readings."""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional


@dataclass
class PhoneReading:
    timestamp: str
    accel_x: float = 0.0
    accel_y: float = 0.0
    accel_z: float = 0.0
    alpha: float = 0.0
    beta: float = 0.0
    gamma: float = 0.0
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    accuracy_m: Optional[float] = None
    network_rtt_ms: Optional[float] = None
    network_downlink_mbps: Optional[float] = None
    network_type: str = ""

    @property
    def accel_mag(self) -> float:
        return math.sqrt(self.accel_x ** 2 + self.accel_y ** 2 + self.accel_z ** 2)


@dataclass
class WifiNetwork:
    ssid: str
    signal_pct: int
    channel: int = 0
    auth: str = ""


@dataclass
class ProximitySnapshot:
    timestamp: str
    device_id: str
    dm_dev: float  # motion deviation (accel magnitude)
    do_dev: float  # orientation deviation
    dwi_dev: float  # wifi / network deviation
    dgeo_dev: float  # GPS accuracy deviation
    q_proximity: float
    source: str
    wifi_networks: int = 0
    phone_readings: int = 0


class SurveyStore:
    """Session-scoped proximity survey buffer."""

    def __init__(self, max_readings: int = 500):
        self._phone: Dict[str, List[PhoneReading]] = {}
        self._wifi: List[WifiNetwork] = []
        self._wifi_scanned_at: Optional[str] = None
        self._max = max_readings
        self._motion_baseline = 9.81
        self._orient_baseline = (0.0, 45.0, 0.0)
        self._rtt_baseline = 50.0
        self._geo_accuracy_baseline = 20.0

    def add_phone_batch(self, device_id: str, readings: List[Dict[str, Any]]) -> int:
        bucket = self._phone.setdefault(device_id, [])
        for r in readings:
            bucket.append(
                PhoneReading(
                    timestamp=r.get("timestamp") or datetime.now(timezone.utc).isoformat(),
                    accel_x=float(r.get("accel_x", 0)),
                    accel_y=float(r.get("accel_y", 0)),
                    accel_z=float(r.get("accel_z", 0)),
                    alpha=float(r.get("alpha", 0)),
                    beta=float(r.get("beta", 0)),
                    gamma=float(r.get("gamma", 0)),
                    latitude=r.get("latitude"),
                    longitude=r.get("longitude"),
                    accuracy_m=r.get("accuracy_m"),
                    network_rtt_ms=r.get("network_rtt_ms"),
                    network_downlink_mbps=r.get("network_downlink_mbps"),
                    network_type=str(r.get("network_type", "")),
                )
            )
        if len(bucket) > self._max:
            self._phone[device_id] = bucket[-self._max :]
        return len(readings)

    def set_wifi_scan(self, networks: List[WifiNetwork]) -> None:
        self._wifi = networks
        self._wifi_scanned_at = datetime.now(timezone.utc).isoformat()

    def latest_phone(self, device_id: str) -> Optional[PhoneReading]:
        bucket = self._phone.get(device_id, [])
        return bucket[-1] if bucket else None

    def build_snapshot(self, device_id: str = "default") -> ProximitySnapshot:
        reading = self.latest_phone(device_id)
        wifi_signal = max((n.signal_pct for n in self._wifi), default=50)

        if reading:
            dm = abs(reading.accel_mag - self._motion_baseline)
            ba, bb, bg = self._orient_baseline
            do = (
                abs(reading.alpha - ba) / 360.0
                + abs(reading.beta - bb) / 180.0
                + abs(reading.gamma - bg) / 360.0
            ) / 3.0
            dwi = abs((reading.network_rtt_ms or self._rtt_baseline) - self._rtt_baseline) / 100.0
            if self._wifi:
                dwi = max(dwi, abs(wifi_signal - 70) / 70.0)
            dgeo = abs((reading.accuracy_m or self._geo_accuracy_baseline) - self._geo_accuracy_baseline) / 50.0
            ts = reading.timestamp
            src = "phone+wifi" if self._wifi else "phone"
        else:
            dm = do = dgeo = 0.0
            dwi = abs(wifi_signal - 70) / 70.0 if self._wifi else 0.0
            ts = self._wifi_scanned_at or datetime.now(timezone.utc).isoformat()
            src = "wifi-only" if self._wifi else "none"

        q_prox = dm * 0.35 + do * 0.25 + dwi * 0.25 + dgeo * 0.15
        return ProximitySnapshot(
            timestamp=ts,
            device_id=device_id,
            dm_dev=round(dm, 4),
            do_dev=round(do, 4),
            dwi_dev=round(dwi, 4),
            dgeo_dev=round(dgeo, 4),
            q_proximity=round(q_prox, 4),
            source=src,
            wifi_networks=len(self._wifi),
            phone_readings=len(self._phone.get(device_id, [])),
        )

    def fused_q(self, environmental_q: float, device_id: str = "default") -> Dict[str, Any]:
        prox = self.build_snapshot(device_id)
        return {
            "Q_environmental": environmental_q,
            "Q_proximity": prox.q_proximity,
            "Q_total": round(environmental_q + prox.q_proximity, 4),
            "proximity": {
                "DM": prox.dm_dev,
                "DO": prox.do_dev,
                "DWi": prox.dwi_dev,
                "DGeo": prox.dgeo_dev,
                "source": prox.source,
                "device_id": device_id,
            },
        }

    def status(self) -> Dict[str, Any]:
        devices = list(self._phone.keys())
        return {
            "devices": devices,
            "wifi_networks": len(self._wifi),
            "wifi_scanned_at": self._wifi_scanned_at,
            "readings_per_device": {d: len(self._phone[d]) for d in devices},
        }


# Global singleton for API + bots
STORE = SurveyStore()