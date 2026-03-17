
import os
import sys
from dotenv import load_dotenv

# Add current dir to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from email_service import EmailService

# Load env vars
load_dotenv()

def test_email():
    print("📧 Testing Email Service...")
    
    smtp_user = os.getenv("SMTP_USER")
    smtp_pass = os.getenv("SMTP_PASSWORD")
    
    print(f"   SMTP User: {smtp_user if smtp_user else 'NOT SET'}")
    print(f"   SMTP Pass: {'********' if smtp_pass else 'NOT SET'}")

    if not smtp_user or not smtp_pass:
        print("❌ Error: SMTP credentials missing in .env")
        return

    to_email = input("Enter your email to receive a test message: ").strip()
    if not to_email:
        print("Skipped.")
        return

    service = EmailService()
    result = service.send_email(
        to_email=to_email,
        subject="Test Email from MatrixLead",
        body_text="If you are reading this, your email configuration is working perfectly! 🚀"
    )
    
    print(f"Result: {result}")

if __name__ == "__main__":
    test_email()
