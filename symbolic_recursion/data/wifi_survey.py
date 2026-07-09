"""WiFi environment survey — scan nearby networks from the host machine."""

from __future__ import annotations

import platform
import re
import subprocess
from typing import List

from .survey_store import WifiNetwork


def scan_wifi_networks() -> List[WifiNetwork]:
    """Scan WiFi on Windows via netsh. Returns empty on other OS or failure."""
    if platform.system() != "Windows":
        return _scan_fallback()

    try:
        result = subprocess.run(
            ["netsh", "wlan", "show", "networks", "mode=bssid"],
            capture_output=True,
            text=True,
            timeout=15,
            encoding="utf-8",
            errors="replace",
        )
        if result.returncode != 0:
            return _scan_fallback()
        return _parse_netsh(result.stdout)
    except Exception:
        return _scan_fallback()


def _parse_netsh(text: str) -> List[WifiNetwork]:
    networks: List[WifiNetwork] = []
    current_ssid = ""
    for line in text.splitlines():
        line = line.strip()
        m_ssid = re.match(r"SSID \d+ : (.+)", line)
        if m_ssid:
            current_ssid = m_ssid.group(1).strip()
            continue
        m_sig = re.search(r"Signal\s*:\s*(\d+)%", line)
        m_ch = re.search(r"Channel\s*:\s*(\d+)", line)
        m_auth = re.search(r"Authentication\s*:\s*(.+)", line)
        if m_sig and current_ssid:
            networks.append(
                WifiNetwork(
                    ssid=current_ssid,
                    signal_pct=int(m_sig.group(1)),
                    channel=int(m_ch.group(1)) if m_ch else 0,
                    auth=m_auth.group(1).strip() if m_auth else "",
                )
            )
            current_ssid = ""
    # Deduplicate by SSID keeping strongest signal
    best: dict[str, WifiNetwork] = {}
    for n in networks:
        if n.ssid not in best or n.signal_pct > best[n.ssid].signal_pct:
            best[n.ssid] = n
    return sorted(best.values(), key=lambda x: x.signal_pct, reverse=True)


def _scan_fallback() -> List[WifiNetwork]:
    """Placeholder when WiFi scan unavailable."""
    return []