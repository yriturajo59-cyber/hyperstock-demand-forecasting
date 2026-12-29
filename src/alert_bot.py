"""
HyperStock: Telegram stockout alert dispatcher.
Set TELEGRAM_BOT_TOKEN and TELEGRAM_CHAT_ID in your environment before calling.
"""

import os
import requests
import pandas as pd

BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "")
CHAT_ID = os.getenv("TELEGRAM_CHAT_ID", "")

def send_telegram_alert(message: str) -> bool:
    """Sends a markdown alert message to a configured Telegram chat."""
    if not BOT_TOKEN or not CHAT_ID:
        print("Telegram alert skipped: TELEGRAM_BOT_TOKEN or TELEGRAM_CHAT_ID not set.")
        return False

    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    payload = {
        "chat_id": CHAT_ID,
        "text": message,
        "parse_mode": "Markdown",
    }
    try:
        resp = requests.post(url, json=payload, timeout=8)
        return resp.status_code == 200
    except Exception as e:
        print(f"Telegram Alert Error: {e}")
        return False

def dispatch_critical_stockout_alerts(opt_df: pd.DataFrame) -> int:
    """Finds SKUs in CRITICAL_STOCKOUT_RISK and dispatches a summary alert."""
    critical = opt_df[opt_df["risk_quadrant"] == "CRITICAL_STOCKOUT_RISK"]
    if critical.empty:
        return 0

    msg = "*[HyperStock Stockout Alert]*\n"
    msg += f"Critical SKUs at risk: *{len(critical)}*\n\n"

    for _, row in critical.head(5).iterrows():
        msg += f"- *{row['sku_name']}*\n"
        msg += f"  Stock left: `{row['current_stock']} units` ({row['hours_remaining']} hrs)\n"
        msg += f"  ROP: `{row['reorder_point']} units` | Suggested PO: `+{row['recommended_reorder_qty']} units`\n\n"

    send_telegram_alert(msg)
    return len(critical)
