import html
import logging
import time

import requests
from decouple import config

logger = logging.getLogger(__name__)

BOT_TOKEN = (config("TELEGRAM_BOT_TOKEN", default="") or "").strip()
CHAT_ID = (config("TELEGRAM_CHAT_ID", default="") or "").strip()


def format_contact_payload(title: str, fields: dict) -> str:
    lines = [f"<b>{html.escape(title)}</b>"]
    for key, value in fields.items():
        if value in (None, ""):
            continue
        label = " ".join(w.capitalize() for w in str(key).replace("_", " ").split())
        lines.append(f"<b>{html.escape(label)}:</b> {html.escape(str(value))}")
    return "\n".join(lines)


def tg_get_chat() -> bool:
    if not BOT_TOKEN or not CHAT_ID:
        logger.error(
            "Telegram not configured: missing TELEGRAM_BOT_TOKEN or TELEGRAM_CHAT_ID"
        )
        return False

    url = f"https://api.telegram.org/bot{BOT_TOKEN}/getChat"
    try:
        r = requests.get(url, params={"chat_id": CHAT_ID}, timeout=10)
        data = r.json()
    except Exception:
        logger.error("getChat failed (non-JSON): %s", getattr(r, "text", "")[:300])
        return False

    if data.get("ok"):
        title = data["result"].get("title") or data["result"].get("username") or CHAT_ID
        logger.info("Telegram chat reachable: %s (%s)", title, CHAT_ID)
        return True

    logger.error("getChat failed: %s", data)
    return False


def send_message(text: str, parse_mode: str | None = "HTML") -> bool:
    if not BOT_TOKEN or not CHAT_ID:
        logger.warning("Telegram not configured: missing BOT_TOKEN or CHAT_ID")
        return False

    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    payload = {
        "chat_id": CHAT_ID,
        "text": text,
        "parse_mode": parse_mode,
        "disable_web_page_preview": True,
    }

    for attempt in range(3):
        try:
            r = requests.post(url, data=payload, timeout=10)
            data = r.json()
            if r.status_code == 200 and data.get("ok"):
                return True
            if r.status_code == 429:
                retry_after = int(data.get("parameters", {}).get("retry_after", 1))
                time.sleep(retry_after + 1)
                continue
            logger.error("Telegram error: %s %s", r.status_code, data)
            return False
        except Exception as e:
            logger.exception("Telegram request failed (attempt %s): %s", attempt + 1, e)
            time.sleep(1 + attempt)

    return False
