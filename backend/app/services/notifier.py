import os
import httpx


async def send_emergency_webhook(title: str, body: str) -> None:
    """
    Sends immediate emergency alert to Telegram Bot and/or LINE Messaging API
    when HIGH_RISK, SOS, or Fall Detection occurs.
    Configure via environment variables:
      TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID
      LINE_CHANNEL_TOKEN, LINE_USER_ID
    """
    text_msg = f"[{title}]\n{body}"

    tg_token = os.getenv("TELEGRAM_BOT_TOKEN")
    tg_chat = os.getenv("TELEGRAM_CHAT_ID")
    if tg_token and tg_chat:
        try:
            async with httpx.AsyncClient(timeout=4.0) as client:
                await client.post(
                    f"https://api.telegram.org/bot{tg_token}/sendMessage",
                    json={"chat_id": tg_chat, "text": text_msg},
                )
        except Exception:
            pass

    line_token = os.getenv("LINE_CHANNEL_TOKEN")
    line_user = os.getenv("LINE_USER_ID")
    if line_token and line_user:
        try:
            async with httpx.AsyncClient(timeout=4.0) as client:
                await client.post(
                    "https://api.line.me/v2/bot/message/push",
                    headers={"Authorization": f"Bearer {line_token}"},
                    json={"to": line_user, "messages": [{"type": "text", "text": text_msg}]},
                )
        except Exception:
            pass
