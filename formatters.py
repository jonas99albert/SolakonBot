"""
Nachrichten-Formatter
Wandelt Sensor-Daten in schöne Telegram-Nachrichten um
"""

from datetime import datetime
from zoneinfo import ZoneInfo
from ha_client import val

TZ = ZoneInfo("Europe/Berlin")


def _now() -> str:
    return datetime.now(TZ).strftime("%d.%m.%Y %H:%M")


def _battery_bar(soc: float | None) -> str:
    """Zeigt einen ASCII-Ladebalken für den SOC."""
    if soc is None:
        return "░░░░░░░░░░ –%"
    filled = int(soc / 10)
    bar = "█" * filled + "░" * (10 - filled)
    emoji = "🟢" if soc >= 70 else "🟡" if soc >= 30 else "🔴"
    return f"{emoji} {bar} {soc:.0f}%"


def _battery_flow(power: float | None) -> str:
    """Zeigt Laderichtung der Batterie."""
    if power is None:
        return "❓ Unbekannt"
    if power > 50:
        return f"🔺 Laden  (+{power:.0f} W)"
    elif power < -50:
        return f"🔻 Entladen ({power:.0f} W)"
    else:
        return "⏸ Standby"


def _pv_status(power: float | None) -> str:
    if power is None:
        return "❓"
    if power > 1000:
        return "☀️ Vollbetrieb"
    elif power > 200:
        return "⛅ Teillast"
    elif power > 0:
        return "🌥 Gering"
    else:
        return "🌙 Inaktiv"


# ──────────────────────────────────────────────
#  Live Status
# ──────────────────────────────────────────────
def format_status(data: dict) -> str:
    pv = data.get("pv_power")
    load = data.get("load_power")
    batt = data.get("battery_power")
    soc = data.get("battery_soc")

    lines = [
        f"⚡ *Live-Status* | {_now()}",
        "",
        f"☀️ *PV-Leistung:*  {val(data, 'pv_power', ' W', 0)}  {_pv_status(pv)}",
        f"🏠 *Verbrauch:*    {val(data, 'load_power', ' W', 0)}",
        f"🔌 *Netzleistung:* {val(data, 'active_power', ' W', 0)}",
        "",
        "🔋 *Batterie*",
        f"   {_battery_bar(soc)}",
        f"   {_battery_flow(batt)}",
        f"   Spannung: {val(data, 'battery_voltage', ' V')}",
        "",
        f"🌐 Netzfrequenz: {val(data, 'grid_freq', ' Hz', 2)}",
        f"📊 Leistungsfaktor: {val(data, 'power_factor', '', 3)}",
        f"📡 Netzstatus: {_network_str(data.get('network_status'))}",
    ]
    return "\n".join(lines)


# ──────────────────────────────────────────────
#  Batterie-Detail
# ──────────────────────────────────────────────
def format_battery(data: dict) -> str:
    soc = data.get("battery_soc")
    power = data.get("battery_power")

    try:
        pv = float(data.get("pv_power") or 0)
        load = float(data.get("load_power") or 0)
        batt = float(power or 0)
        net = pv - load - batt
        grid_hint = f"{net:+.0f} W {'→ Einspeisung' if net > 0 else '← Bezug'}"
    except Exception:
        grid_hint = "–"

    lines = [
        f"🔋 *Batterie-Detail* | {_now()}",
        "",
        f"Ladestand:    {_battery_bar(soc)}",
        f"Status:       {_battery_flow(power)}",
        "",
        f"Spannung:     {val(data, 'battery_voltage', ' V')}",
        f"Strom:        {val(data, 'battery_current', ' A')}",
        f"Leistung:     {val(data, 'battery_power', ' W', 0)}",
        f"Temperatur:   {val(data, 'battery_temp', ' °C')}",
        "",
        f"💡 Netto-Bilanz: {grid_hint}",
    ]
    return "\n".join(lines)


# ──────────────────────────────────────────────
#  PV-Strings
# ──────────────────────────────────────────────
def format_pv_strings(data: dict) -> str:
    lines = [
        f"☀️ *PV-String-Übersicht* | {_now()}",
        "",
        f"*Gesamt-PV-Leistung:* {val(data, 'pv_power', ' W', 0)}",
        "",
    ]

    for i in range(1, 5):
        v = data.get(f"pv{i}_voltage")
        c = data.get(f"pv{i}_current")
        if v is not None and c is not None:
            try:
                p = float(v) * float(c)
                power_str = f"{p:.0f} W"
                active = "🟢" if p > 10 else "⚫"
            except Exception:
                power_str = "–"
                active = "⚫"
            lines.append(
                f"{active} *String {i}:*  "
                f"{val(data, f'pv{i}_voltage', ' V')}  "
                f"{val(data, f'pv{i}_current', ' A')}  "
                f"→ *{power_str}*"
            )

    return "\n".join(lines)


# ──────────────────────────────────────────────
#  Energie-Statistiken
# ──────────────────────────────────────────────
def format_energy(data: dict) -> str:
    daily = data.get("daily_energy")
    total = data.get("total_energy")

    try:
        savings_daily = float(daily or 0) * 0.30  # ~0,30 €/kWh
    except Exception:
        savings_daily = 0

    try:
        savings_total = float(total or 0) * 0.30
    except Exception:
        savings_total = 0

    lines = [
        f"📊 *Energie-Statistik* | {_now()}",
        "",
        f"⚡ *Heute erzeugt:*   {val(data, 'daily_energy', ' kWh', 2)}",
        f"💰 *Ersparnis heute:* ca. {savings_daily:.2f} €",
        "",
        f"📈 *Gesamt erzeugt:*  {val(data, 'total_energy', ' kWh', 1)}",
        f"💰 *Gesamt-Ersparnis:* ca. {savings_total:.0f} €",
        "",
        "_Strompreis-Annahme: 0,30 €/kWh_",
    ]
    return "\n".join(lines)


# ──────────────────────────────────────────────
#  Tagesbericht
# ──────────────────────────────────────────────
def format_daily_summary(data: dict) -> str:
    pv = data.get("pv_power")
    daily = data.get("daily_energy")
    soc = data.get("battery_soc")
    load = data.get("load_power")
    total = data.get("total_energy")

    try:
        savings = float(daily or 0) * 0.30
    except Exception:
        savings = 0

    # Bewertung des Tages
    try:
        d = float(daily or 0)
        if d >= 10:
            bewertung = "🌟 Ausgezeichneter Solartag!"
        elif d >= 5:
            bewertung = "✅ Guter Solartag"
        elif d >= 1:
            bewertung = "⛅ Mäßiger Ertrag"
        else:
            bewertung = "🌧 Kaum Ertrag heute"
    except Exception:
        bewertung = ""

    lines = [
        f"📋 *Tagesbericht* – {datetime.now(TZ).strftime('%d.%m.%Y')}",
        f"_{bewertung}_",
        "",
        "━━━━━━━━━━━━━━━━━━━━",
        "☀️ *Solar*",
        f"  Ertrag heute:   {val(data, 'daily_energy', ' kWh', 2)}",
        f"  Aktuelle Leis.: {val(data, 'pv_power', ' W', 0)}  {_pv_status(pv)}",
        f"  Gesamtertrag:   {val(data, 'total_energy', ' kWh', 1)}",
        "",
        "🔋 *Batterie*",
        f"  {_battery_bar(soc)}",
        f"  {_battery_flow(data.get('battery_power'))}",
        f"  Temperatur:     {val(data, 'battery_temp', ' °C')}",
        "",
        "🏠 *Verbrauch*",
        f"  Aktuell:        {val(data, 'load_power', ' W', 0)}",
        "",
        "💰 *Ersparnisse*",
        f"  Heute:          ca. {savings:.2f} €",
        "",
        "🌐 *Netz*",
        f"  Frequenz:       {val(data, 'grid_freq', ' Hz', 2)}",
        f"  Status:         {_network_str(data.get('network_status'))}",
        "━━━━━━━━━━━━━━━━━━━━",
        f"_Stand: {_now()}_",
    ]
    return "\n".join(lines)


# ──────────────────────────────────────────────
#  Hilfe
# ──────────────────────────────────────────────
def format_help() -> str:
    return (
        "❓ *Solakon ONE Bot – Befehle*\n"
        "\n"
        "/start    – Hauptmenü mit Buttons\n"
        "/status   – ⚡ Live-Status (PV, Batterie, Netz)\n"
        "/battery  – 🔋 Batterie-Detailansicht\n"
        "/pv       – ☀️ PV-String-Übersicht\n"
        "/energy   – 📊 Energie-Statistiken & Ersparnis\n"
        "/daily    – 📋 Tagesbericht (manuell)\n"
        "/help     – ❓ Diese Hilfe\n"
        "\n"
        "_Der tägliche Bericht wird automatisch zur konfigurierten Uhrzeit gesendet._"
    )


# ──────────────────────────────────────────────
#  Hilfsfunktionen
# ──────────────────────────────────────────────
def _network_str(status) -> str:
    if status is None:
        return "–"
    try:
        s = int(float(status))
        return {0: "🔴 Offline", 1: "🟢 Online"}.get(s, f"❓ Code {s}")
    except Exception:
        return str(status)
