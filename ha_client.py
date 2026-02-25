"""
Home Assistant REST API Client
Holt Sensor-Daten aus Home Assistant
"""

import asyncio
import logging
from typing import Any

import aiohttp

logger = logging.getLogger(__name__)


class HomeAssistantClient:
    def __init__(self, base_url: str, token: str):
        self.base_url = base_url.rstrip("/")
        self.headers = {
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
        }

    async def get_state(self, entity_id: str) -> dict[str, Any]:
        """Einzelnen Sensor-Zustand abrufen."""
        url = f"{self.base_url}/api/states/{entity_id}"
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(url, headers=self.headers, timeout=aiohttp.ClientTimeout(total=10)) as resp:
                    if resp.status == 200:
                        return await resp.json()
                    logger.warning(f"Sensor {entity_id} nicht gefunden (HTTP {resp.status})")
                    return {}
        except Exception as e:
            logger.error(f"Fehler beim Abrufen von {entity_id}: {e}")
            return {}

    async def get_states(self, entity_ids: list[str]) -> dict[str, dict]:
        """Mehrere Sensoren parallel abrufen."""
        tasks = [self.get_state(eid) for eid in entity_ids]
        results = await asyncio.gather(*tasks)
        return {eid: result for eid, result in zip(entity_ids, results)}

    async def get_all_sensors(self) -> dict[str, Any]:
        """Alle relevanten Solakon-Sensoren auf einmal holen."""
        from config import Config
        cfg = Config()

        sensor_map = {
            "pv_power": cfg.SENSOR_PV_POWER,
            "pv1_voltage": cfg.SENSOR_PV1_VOLTAGE,
            "pv1_current": cfg.SENSOR_PV1_CURRENT,
            "pv2_voltage": cfg.SENSOR_PV2_VOLTAGE,
            "pv2_current": cfg.SENSOR_PV2_CURRENT,
            "pv3_voltage": cfg.SENSOR_PV3_VOLTAGE,
            "pv3_current": cfg.SENSOR_PV3_CURRENT,
            "pv4_voltage": cfg.SENSOR_PV4_VOLTAGE,
            "pv4_current": cfg.SENSOR_PV4_CURRENT,
            "battery_power": cfg.SENSOR_BATTERY_POWER,
            "battery_soc": cfg.SENSOR_BATTERY_SOC,
            "battery_voltage": cfg.SENSOR_BATTERY_VOLTAGE,
            "battery_current": cfg.SENSOR_BATTERY_CURRENT,
            "battery_temp": cfg.SENSOR_BATTERY_TEMP,
            "load_power": cfg.SENSOR_LOAD_POWER,
            "active_power": cfg.SENSOR_ACTIVE_POWER,
            "reactive_power": cfg.SENSOR_REACTIVE_POWER,
            "daily_energy": cfg.SENSOR_DAILY_ENERGY,
            "total_energy": cfg.SENSOR_TOTAL_ENERGY,
            "grid_freq": cfg.SENSOR_GRID_FREQ,
            "power_factor": cfg.SENSOR_POWER_FACTOR,
            "network_status": cfg.SENSOR_NETWORK_STATUS,
        }

        entity_ids = list(sensor_map.values())
        raw_states = await self.get_states(entity_ids)

        # Umkehren: entity_id → key
        reverse = {v: k for k, v in sensor_map.items()}

        result = {}
        for entity_id, state_data in raw_states.items():
            key = reverse.get(entity_id, entity_id)
            if state_data:
                raw = state_data.get("state", "unavailable")
                try:
                    result[key] = float(raw)
                except (ValueError, TypeError):
                    result[key] = raw
            else:
                result[key] = None

        return result


def val(data: dict, key: str, unit: str = "", decimals: int = 1, fallback: str = "–") -> str:
    """Hilfsfunktion: Wert formatieren oder Fallback anzeigen."""
    v = data.get(key)
    if v is None or v == "unavailable":
        return fallback
    try:
        f = float(v)
        return f"{f:.{decimals}f}{unit}"
    except (ValueError, TypeError):
        return str(v)
