
import os
import requests
import logging
from typing import Optional, Dict, Any
from dotenv import load_dotenv

load_dotenv()
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("telegram_service")

class TelegramService:
    """
    Telegram Bot API service for automated messaging.
    
    Setup:
    1. Chat with @BotFather on Telegram
    2. /newbot
    3. Get Token -> TELEGRAM_BOT_TOKEN in .env
    """
    
    def __init__(self):
        self.token = os.getenv("TELEGRAM_BOT_TOKEN", "")
        self.base_url = f"https://api.telegram.org/bot{self.token}"
        self.bot_username = os.getenv("TELEGRAM_BOT_USERNAME", "")
        
    def is_configured(self) -> bool:
        return bool(self.token)
        
    def get_me(self):
        """Verify token and get bot info."""
        if not self.token: return None
        try:
            resp = requests.get(f"{self.base_url}/getMe")
            resp.raise_for_status()
            return resp.json()
        except Exception as e:
            logger.error(f"Telegram Config Error: {e}")
            return None

    def send_message(self, chat_id: str, text: str, reply_markup: Optional[Dict] = None) -> Dict[str, Any]:
        """Send a text message to a chat_id."""
        if not self.token:
            logger.error("Telegram token not set.")
            return {"status": "error", "message": "Token missing"}
            
        payload = {
            "chat_id": chat_id,
            "text": text,
            "parse_mode": "Markdown"
        }
        if reply_markup:
            payload["reply_markup"] = reply_markup
        
        try:
            resp = requests.post(f"{self.base_url}/sendMessage", json=payload)
            resp.raise_for_status()
            return {"status": "sent", "response": resp.json()}
        except Exception as e:
            logger.error(f"Failed to send Telegram message: {e}")
            return {"status": "error", "message": str(e)}

    def set_webhook(self, webhook_url: str) -> bool:
        """Set the webhook URL for incoming messages."""
        if not self.token: return False
        try:
            logger.info(f"Setting Telegram webhook to: {webhook_url}")
            resp = requests.get(f"{self.base_url}/setWebhook?url={webhook_url}")
            logger.info(f"Webhook Result: {resp.text}")
            return resp.status_code == 200
        except Exception as e:
            logger.error(f"Webhook Error: {e}")
            return False
