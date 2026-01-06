
#!/usr/bin/env python3
"""
Telegram Bot Setup Script for MatrixLead.ai
"""
import os
import sys
import time
from pathlib import Path

def get_input(prompt):
    return input(f"{prompt}: ").strip()

def main():
    print("\n" + "="*60)
    print("🤖 Telegram Bot Setup")
    print("="*60 + "\n")
    
    print("1. Open Telegram and search for @BotFather")
    print("2. Send command: /newbot")
    print("3. Follow instructions to name your bot")
    print("4. Copy the API TOKEN provided")
    print("-" * 40)
    
    token = get_input("Enter your Telegram API Token")
    username = get_input("Enter your Bot Username (without @)")
    
    if not token:
        print("❌ Token is required!")
        return

    # Path to agents/.env
    env_path = Path(__file__).parent / "agents" / ".env"
    
    # Read existing
    content = ""
    if env_path.exists():
        with open(env_path, "r") as f:
            content = f.read()
            
    # Filter out old telegram config if exists
    lines = [L for L in content.splitlines() if "TELEGRAM_" not in L]
    
    # Append new config
    lines.append(f"\n# Telegram Configuration")
    lines.append(f"TELEGRAM_BOT_TOKEN={token}")
    lines.append(f"TELEGRAM_BOT_USERNAME={username}")
    
    with open(env_path, "w") as f:
        f.write("\n".join(lines))
        
    print(f"\n✅ Configuration saved to {env_path}")
    
    # Test connection
    print("\nTesting connection...")
    sys.path.append(str(Path(__file__).parent / "agents"))
    try:
        from telegram_service import TelegramService
        bot = TelegramService()
        info = bot.get_me()
        if info and info.get("ok"):
            print(f"✅ Connected to Bot: {info['result']['first_name']} (@{info['result']['username']})")
            
            # Webhook Setup
            print("\n⚙️  Webhook Setup")
            print("For the bot to reply, we need to set the Webhook URL.")
            print("Use your Cloudflare/Ngrok URL (e.g., https://xyz.trycloudflare.com)")
            
            public_url = get_input("Enter your Public HTTPS URL (leave empty to skip)")
            if public_url:
                if not public_url.startswith("http"):
                    public_url = "https://" + public_url
                
                # Append /telegram_webhook if not present
                if not public_url.endswith("telegram_webhook"):
                    if public_url.endswith("/"):
                        public_url += "telegram_webhook"
                    else:
                        public_url += "/telegram_webhook"
                
                if bot.set_webhook(public_url):
                    print(f"✅ Webhook set to: {public_url}")
                else:
                    print("❌ Failed to set webhook.")
        else:
            print("❌ Invalid Token. Please check and try again.")
            
    except ImportError:
        print("⚠️  Could not import telegram_service. Make sure you are in the project root.")
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    main()
