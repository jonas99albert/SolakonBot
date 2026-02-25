"""
Solakon ONE Telegram Bot
Tägliche Zusammenfassung und Live-Übersichten deiner PV-Anlage
"""

import asyncio
import logging
from datetime import datetime, time
from zoneinfo import ZoneInfo

from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application,
    CommandHandler,
    CallbackQueryHandler,
    ContextTypes,
)
from apscheduler.schedulers.asyncio import AsyncIOScheduler

from config import Config
from ha_client import HomeAssistantClient
from formatters import (
    format_status,
    format_daily_summary,
    format_battery,
    format_energy,
    format_pv_strings,
    format_help,
)

# Logging setup
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger(__name__)

config = Config()
ha = HomeAssistantClient(config.HA_URL, config.HA_TOKEN)


# ──────────────────────────────────────────────
#  Hilfsfunktion: Zugriff prüfen
# ──────────────────────────────────────────────
def is_allowed(update: Update) -> bool:
    """Nur erlaubte Chat-IDs dürfen den Bot nutzen."""
    if not config.ALLOWED_CHAT_IDS:
        return True  # Offen, wenn keine Whitelist gesetzt
    return str(update.effective_chat.id) in config.ALLOWED_CHAT_IDS


# ──────────────────────────────────────────────
#  Command Handler
# ──────────────────────────────────────────────
async def cmd_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_allowed(update):
        return
    keyboard = [
        [
            InlineKeyboardButton("⚡ Live-Status", callback_data="status"),
            InlineKeyboardButton("🔋 Batterie", callback_data="battery"),
        ],
        [
            InlineKeyboardButton("☀️ PV-Strings", callback_data="pv"),
            InlineKeyboardButton("📊 Energie", callback_data="energy"),
        ],
        [
            InlineKeyboardButton("📋 Tagesbericht", callback_data="daily"),
            InlineKeyboardButton("❓ Hilfe", callback_data="help"),
        ],
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    await update.message.reply_text(
        "☀️ *Willkommen beim Solakon ONE Bot!*\n\n"
        "Wähle eine Übersicht oder nutze die Befehle:\n"
        "`/status` · `/battery` · `/pv` · `/energy` · `/daily`",
        parse_mode="Markdown",
        reply_markup=reply_markup,
    )


async def cmd_status(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_allowed(update):
        return
    msg = await update.message.reply_text("⏳ Lade Live-Daten…")
    data = await ha.get_all_sensors()
    text = format_status(data)
    await msg.edit_text(text, parse_mode="Markdown")


async def cmd_battery(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_allowed(update):
        return
    msg = await update.message.reply_text("⏳ Lade Batterie-Daten…")
    data = await ha.get_all_sensors()
    text = format_battery(data)
    await msg.edit_text(text, parse_mode="Markdown")


async def cmd_pv(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_allowed(update):
        return
    msg = await update.message.reply_text("⏳ Lade PV-Daten…")
    data = await ha.get_all_sensors()
    text = format_pv_strings(data)
    await msg.edit_text(text, parse_mode="Markdown")


async def cmd_energy(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_allowed(update):
        return
    msg = await update.message.reply_text("⏳ Lade Energie-Statistiken…")
    data = await ha.get_all_sensors()
    text = format_energy(data)
    await msg.edit_text(text, parse_mode="Markdown")


async def cmd_daily(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_allowed(update):
        return
    msg = await update.message.reply_text("⏳ Erstelle Tagesbericht…")
    data = await ha.get_all_sensors()
    text = format_daily_summary(data)
    await msg.edit_text(text, parse_mode="Markdown")


async def cmd_help(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_allowed(update):
        return
    await update.message.reply_text(format_help(), parse_mode="Markdown")


# ──────────────────────────────────────────────
#  Inline-Button Handler
# ──────────────────────────────────────────────
async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    data = await ha.get_all_sensors()

    formatters = {
        "status": format_status,
        "battery": format_battery,
        "pv": format_pv_strings,
        "energy": format_energy,
        "daily": format_daily_summary,
        "help": lambda _: format_help(),
    }

    formatter = formatters.get(query.data)
    if formatter:
        text = formatter(data)
        keyboard = [[InlineKeyboardButton("🔄 Aktualisieren", callback_data=query.data)]]
        await query.edit_message_text(
            text,
            parse_mode="Markdown",
            reply_markup=InlineKeyboardMarkup(keyboard),
        )


# ──────────────────────────────────────────────
#  Täglicher Zusammenfassungs-Job
# ──────────────────────────────────────────────
async def send_daily_summary(app: Application):
    """Wird täglich um die konfigurierte Uhrzeit ausgeführt."""
    logger.info("Sende tägliche Zusammenfassung…")
    data = await ha.get_all_sensors()
    text = format_daily_summary(data)

    for chat_id in config.DAILY_SUMMARY_CHAT_IDS:
        try:
            await app.bot.send_message(
                chat_id=chat_id,
                text=text,
                parse_mode="Markdown",
            )
        except Exception as e:
            logger.error(f"Fehler beim Senden an {chat_id}: {e}")


# ──────────────────────────────────────────────
#  Main
# ──────────────────────────────────────────────
def main():
    app = Application.builder().token(config.TELEGRAM_TOKEN).build()

    # Commands
    app.add_handler(CommandHandler("start", cmd_start))
    app.add_handler(CommandHandler("status", cmd_status))
    app.add_handler(CommandHandler("battery", cmd_battery))
    app.add_handler(CommandHandler("pv", cmd_pv))
    app.add_handler(CommandHandler("energy", cmd_energy))
    app.add_handler(CommandHandler("daily", cmd_daily))
    app.add_handler(CommandHandler("help", cmd_help))
    app.add_handler(CallbackQueryHandler(button_handler))

    # Scheduler für tägliche Zusammenfassung
    tz = ZoneInfo(config.TIMEZONE)
    summary_time = time(
        hour=config.DAILY_SUMMARY_HOUR,
        minute=config.DAILY_SUMMARY_MINUTE,
        tzinfo=tz,
    )

    scheduler = AsyncIOScheduler(timezone=str(tz))
    scheduler.add_job(
        send_daily_summary,
        trigger="cron",
        hour=config.DAILY_SUMMARY_HOUR,
        minute=config.DAILY_SUMMARY_MINUTE,
        args=[app],
    )
    scheduler.start()

    logger.info(
        f"Bot gestartet. Tägliche Zusammenfassung um "
        f"{config.DAILY_SUMMARY_HOUR:02d}:{config.DAILY_SUMMARY_MINUTE:02d} {config.TIMEZONE}"
    )

    app.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()
