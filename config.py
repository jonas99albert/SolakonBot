"""
Konfiguration – liest aus .env Datei oder Umgebungsvariablen
"""

import os
from dotenv import load_dotenv

load_dotenv()


class Config:
    # ── Telegram ──────────────────────────────
    TELEGRAM_TOKEN: str = os.getenv("TELEGRAM_TOKEN", "")

    # Kommagetrennte Chat-IDs, die den Bot nutzen dürfen
    # Leer lassen = alle dürfen (nicht empfohlen für Produktiv-Einsatz)
    _allowed = os.getenv("ALLOWED_CHAT_IDS", "")
    ALLOWED_CHAT_IDS: list[str] = [x.strip() for x in _allowed.split(",") if x.strip()]

    # Chat-IDs, an die tägliche Zusammenfassung gesendet wird
    _daily = os.getenv("DAILY_SUMMARY_CHAT_IDS", "")
    DAILY_SUMMARY_CHAT_IDS: list[str] = [x.strip() for x in _daily.split(",") if x.strip()]

    # Uhrzeit der täglichen Zusammenfassung (Standard: 20:00 Uhr)
    DAILY_SUMMARY_HOUR: int = int(os.getenv("DAILY_SUMMARY_HOUR", "20"))
    DAILY_SUMMARY_MINUTE: int = int(os.getenv("DAILY_SUMMARY_MINUTE", "0"))

    # Zeitzone
    TIMEZONE: str = os.getenv("TIMEZONE", "Europe/Berlin")

    # ── Home Assistant ────────────────────────
    HA_URL: str = os.getenv("HA_URL", "http://homeassistant.local:8123")
    HA_TOKEN: str = os.getenv("HA_TOKEN", "")  # Long-Lived Access Token

    # ── Solakon Sensor-IDs ────────────────────
    # Passe diese an deine tatsächlichen Entity-IDs in HA an!
    # Du findest sie unter Einstellungen → Geräte & Dienste → Solakon ONE
    SENSOR_PV_POWER = os.getenv("SENSOR_PV_POWER", "sensor.solakon_one_pv_power")
    SENSOR_PV1_VOLTAGE = os.getenv("SENSOR_PV1_VOLTAGE", "sensor.solakon_one_pv1_voltage")
    SENSOR_PV1_CURRENT = os.getenv("SENSOR_PV1_CURRENT", "sensor.solakon_one_pv1_current")
    SENSOR_PV2_VOLTAGE = os.getenv("SENSOR_PV2_VOLTAGE", "sensor.solakon_one_pv2_voltage")
    SENSOR_PV2_CURRENT = os.getenv("SENSOR_PV2_CURRENT", "sensor.solakon_one_pv2_current")
    SENSOR_PV3_VOLTAGE = os.getenv("SENSOR_PV3_VOLTAGE", "sensor.solakon_one_pv3_voltage")
    SENSOR_PV3_CURRENT = os.getenv("SENSOR_PV3_CURRENT", "sensor.solakon_one_pv3_current")
    SENSOR_PV4_VOLTAGE = os.getenv("SENSOR_PV4_VOLTAGE", "sensor.solakon_one_pv4_voltage")
    SENSOR_PV4_CURRENT = os.getenv("SENSOR_PV4_CURRENT", "sensor.solakon_one_pv4_current")

    SENSOR_BATTERY_POWER = os.getenv("SENSOR_BATTERY_POWER", "sensor.solakon_one_battery_combined_power")
    SENSOR_BATTERY_SOC = os.getenv("SENSOR_BATTERY_SOC", "sensor.solakon_one_battery_soc")
    SENSOR_BATTERY_VOLTAGE = os.getenv("SENSOR_BATTERY_VOLTAGE", "sensor.solakon_one_battery_voltage")
    SENSOR_BATTERY_CURRENT = os.getenv("SENSOR_BATTERY_CURRENT", "sensor.solakon_one_battery_current")
    SENSOR_BATTERY_TEMP = os.getenv("SENSOR_BATTERY_TEMP", "sensor.solakon_one_internal_temperature")

    SENSOR_LOAD_POWER = os.getenv("SENSOR_LOAD_POWER", "sensor.solakon_one_load_power")
    SENSOR_ACTIVE_POWER = os.getenv("SENSOR_ACTIVE_POWER", "sensor.solakon_one_active_power")
    SENSOR_REACTIVE_POWER = os.getenv("SENSOR_REACTIVE_POWER", "sensor.solakon_one_reactive_power")

    SENSOR_DAILY_ENERGY = os.getenv("SENSOR_DAILY_ENERGY", "sensor.solakon_one_daily_energy_generation")
    SENSOR_TOTAL_ENERGY = os.getenv("SENSOR_TOTAL_ENERGY", "sensor.solakon_one_total_energy_generated")

    SENSOR_GRID_FREQ = os.getenv("SENSOR_GRID_FREQ", "sensor.solakon_one_grid_frequency")
    SENSOR_POWER_FACTOR = os.getenv("SENSOR_POWER_FACTOR", "sensor.solakon_one_power_factor")
    SENSOR_NETWORK_STATUS = os.getenv("SENSOR_NETWORK_STATUS", "sensor.solakon_one_network_status")

    def validate(self):
        errors = []
        if not self.TELEGRAM_TOKEN:
            errors.append("TELEGRAM_TOKEN fehlt!")
        if not self.HA_TOKEN:
            errors.append("HA_TOKEN fehlt!")
        if not self.HA_URL:
            errors.append("HA_URL fehlt!")
        if errors:
            raise ValueError("Konfigurationsfehler:\n" + "\n".join(errors))
