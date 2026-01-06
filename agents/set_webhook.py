
import os
import sys
from dotenv import load_dotenv
from telegram_service import TelegramService

# Load environment variables
load_dotenv()

def main():
    service = TelegramService()
    
    if not service.token:
        print("❌ Error: TELEGRAM_BOT_TOKEN is missing in .env")
        return

    print(f"🤖 Bot Token found: {service.token[:5]}...{service.token[-5:]}")
    
    # Get Ngrok URL from user
    print("\nPlease paste your full Ngrok URL below (e.g., https://1234.ngrok-free.app):")
    ngrok_url = input("> ").strip()
    
    # Basic cleanup if they pasted with trailing slash
    if ngrok_url.endswith("/"):
        ngrok_url = ngrok_url[:-1]
        
    full_webhook_url = f"{ngrok_url}/telegram_webhook"
    
    print(f"\nSetting webhook to: {full_webhook_url} ...")
    
    success = service.set_webhook(full_webhook_url)
    
    if success:
        print("✅ Webhook set successfully! Your bot is ready to receive messages.")
    else:
        print("❌ Failed to set webhook. Check your token and try again.")

if __name__ == "__main__":
    main()
