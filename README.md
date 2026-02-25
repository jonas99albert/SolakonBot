# ☀️ Solakon ONE Telegram Bot

Telegram Bot für deine Solakon ONE PV-Anlage mit Home Assistant Integration.

## Features

| Befehl | Beschreibung |
|--------|-------------|
| `/start` | Hauptmenü mit interaktiven Buttons |
| `/status` | Live-Übersicht: PV, Batterie, Netz |
| `/battery` | Batterie-Detail mit Ladebalken |
| `/pv` | PV-String-Übersicht (String 1–4) |
| `/energy` | Energie-Statistiken & Ersparnis-Berechnung |
| `/daily` | Tagesbericht manuell abrufen |

**Automatisch:** Tägliche Zusammenfassung zur konfigurierten Uhrzeit

---

## Einrichtung

### 1. Telegram Bot erstellen

1. Öffne Telegram und schreibe `/newbot` an **@BotFather**
2. Folge den Anweisungen und notiere deinen **Bot-Token**
3. Schreibe deinen Bot an und sende `/start`
4. Schreibe an **@userinfobot** um deine **Chat-ID** zu erhalten

### 2. Home Assistant vorbereiten

1. Öffne Home Assistant
2. Gehe zu: **Profil → Sicherheit → Langlebige Zugriffstoken**
3. Erstelle einen neuen Token und kopiere ihn

### 3. Bot installieren

```bash
# Projektordner erstellen
mkdir ~/solakon_bot && cd ~/solakon_bot

# Dateien hineinkopieren (aus diesem Archiv)

# Virtuelle Umgebung erstellen
python3 -m venv venv
source venv/bin/activate

# Abhängigkeiten installieren
pip install -r requirements.txt

# Konfiguration anlegen
cp .env.example .env
nano .env   # Werte eintragen
```

### 4. `.env` befüllen

```env
TELEGRAM_TOKEN=1234567890:AAF...
ALLOWED_CHAT_IDS=123456789
DAILY_SUMMARY_CHAT_IDS=123456789
DAILY_SUMMARY_HOUR=20
DAILY_SUMMARY_MINUTE=0
HA_URL=http://192.168.1.50:8123
HA_TOKEN=eyJ0eXAi...
```

### 5. Starten

```bash
source venv/bin/activate
python bot.py
```

---

## Autostart (systemd, Raspberry Pi)

```bash
# Service-Datei kopieren
sudo cp solakon-bot.service /etc/systemd/system/

# Pfade in der Service-Datei anpassen (User, WorkingDirectory)
sudo nano /etc/systemd/system/solakon-bot.service

# Aktivieren und starten
sudo systemctl daemon-reload
sudo systemctl enable solakon-bot
sudo systemctl start solakon-bot

# Status prüfen
sudo systemctl status solakon-bot
sudo journalctl -u solakon-bot -f
```

---

## Sensor-IDs anpassen

Die Standard-Entity-IDs passen zur Solakon ONE HA-Integration. Falls deine IDs abweichen,
kannst du sie in der `.env` überschreiben:

```env
SENSOR_PV_POWER=sensor.mein_wechselrichter_pv_power
SENSOR_BATTERY_SOC=sensor.mein_speicher_soc
```

Alle verfügbaren Sensor-Keys findest du in `config.py`.

---

## Beispiel-Ausgaben

**Live-Status:**
```
⚡ Live-Status | 15.03.2024 14:30

☀️ PV-Leistung:  3.450 W  ☀️ Vollbetrieb
🏠 Verbrauch:    1.200 W
🔌 Netzleistung: 2.100 W

🔋 Batterie
   🟢 ████████░░ 82%
   🔺 Laden  (+150 W)
   Spannung: 52.4 V

🌐 Netzfrequenz: 50.02 Hz
📊 Leistungsfaktor: 0.998
📡 Netzstatus: 🟢 Online
```

**Tagesbericht (automatisch um 20:00 Uhr):**
```
📋 Tagesbericht – 15.03.2024
_🌟 Ausgezeichneter Solartag!_

━━━━━━━━━━━━━━━━━━━━
☀️ Solar
  Ertrag heute:   18.45 kWh
  Aktuelle Leis.: 850 W  ⛅ Teillast
  Gesamtertrag:   4.521 kWh

🔋 Batterie
  🟢 ████████░░ 85%
  ...
```

---

## Lizenz

MIT – Nutzung auf eigene Verantwortung.
