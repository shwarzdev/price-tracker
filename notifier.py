import requests
from config import TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID


def send_alert(item, current_price):
    if not TELEGRAM_BOT_TOKEN or not TELEGRAM_CHAT_ID:
        print("  [warn] Telegram not configured, skipping notification")
        return False

    drop_pct = ((item["last_price"] - current_price) / item["last_price"]) * 100
    msg = (
        f"Price drop alert!\n\n"
        f"*{item['name']}*\n"
        f"Target: ${item['target_price']:.2f}\n"
        f"Current: ${current_price:.2f} (was ${item['last_price']:.2f}, -{drop_pct:.1f}%)\n\n"
        f"{item['url']}"
    )

    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
    try:
        r = requests.post(url, json={
            "chat_id": TELEGRAM_CHAT_ID,
            "text": msg,
            "parse_mode": "Markdown",
        }, timeout=10)
        r.raise_for_status()
        return True
    except requests.RequestException as e:
        print(f"  [error] telegram send failed: {e}")
        return False


def send_message(text):
    """Generic message, used for testing the bot connection."""
    if not TELEGRAM_BOT_TOKEN or not TELEGRAM_CHAT_ID:
        print("Telegram not configured.")
        return False

    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
    r = requests.post(url, json={
        "chat_id": TELEGRAM_CHAT_ID,
        "text": text,
    }, timeout=10)
    return r.ok
