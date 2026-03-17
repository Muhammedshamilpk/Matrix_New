# agents/email_service.py
import smtplib
import os
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from dotenv import load_dotenv
import logging
from typing import Optional

load_dotenv()
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("email_service")


class EmailService:
    """
    Email service for sending automated emails to qualified leads.
    Supports both SMTP and Gmail API.
    """
    
    def __init__(self):
        self.smtp_host = os.getenv("SMTP_HOST", "smtp.gmail.com")
        self.smtp_port = int(os.getenv("SMTP_PORT", "587"))
        self.smtp_user = os.getenv("SMTP_USER", "")
        self.smtp_password = os.getenv("SMTP_PASSWORD", "")
        self.from_email = os.getenv("FROM_EMAIL", self.smtp_user)
        self.from_name = os.getenv("FROM_NAME", "MatrixLead AI")
        
    def send_email(
        self,
        to_email: str,
        subject: str,
        body_text: str
    ) -> dict:
        """
        Send a plain text email using SMTP.
        
        Args:
            to_email: Recipient email address
            subject: Email subject
            body_text: Plain text email body
            
        Returns:
            dict with status and message
        """
        if not self.smtp_user or not self.smtp_password:
            logger.error("SMTP credentials not configured")
            return {
                "status": "error",
                "message": "Email service not configured. Please set SMTP_USER and SMTP_PASSWORD in .env"
            }
        
        try:
            # Create plain text message
            msg = MIMEText(body_text, 'plain')
            msg['From'] = f"{self.from_name} <{self.from_email}>"
            msg['To'] = to_email
            msg['Subject'] = subject
            
            # Connect to SMTP server
            logger.info(f"Connecting to SMTP server: {self.smtp_host}:{self.smtp_port}")
            server = smtplib.SMTP(self.smtp_host, self.smtp_port)
            server.starttls()
            
            # Login
            server.login(self.smtp_user, self.smtp_password)
            
            # Send email
            server.send_message(msg)
            server.quit()
            
            logger.info(f"[OK] Email sent successfully to {to_email}")
            return {
                "status": "sent",
                "message": f"Email sent to {to_email}",
                "to": to_email,
                "subject": subject
            }
            
        except smtplib.SMTPAuthenticationError:
            logger.error("SMTP authentication failed")
            return {
                "status": "error",
                "message": "Email authentication failed. Check SMTP credentials."
            }
        except smtplib.SMTPException as e:
            logger.error(f"SMTP error: {e}")
            return {
                "status": "error",
                "message": f"SMTP error: {str(e)}"
            }
        except Exception as e:
            logger.error(f"Failed to send email: {e}")
            return {
                "status": "error",
                "message": f"Failed to send email: {str(e)}"
            }


def generate_qualified_lead_email(lead_data: dict) -> dict:
    """
    Generate personalized plain text email content for leads.
    Handles both Qualified (Success) and Unqualified (Rejection) scenarios.
    
    Args:
        lead_data: Dictionary containing lead information
        
    Returns:
        dict with subject and body (plain text only)
    """
    name = lead_data.get("name", "there")
    company = lead_data.get("company", "your company")
    decision = lead_data.get("decision", "QUALIFIED")
    
    bot_username = os.getenv('TELEGRAM_BOT_USERNAME', 'MatrixLead_2026_Bot')
    telegram_link = f"https://t.me/{bot_username}"

    # SUCCESS PATH: HOT, QUALIFIED (WARM is now treated as Nurture)
    if decision in ["HOT", "QUALIFIED"]:
        if decision == "HOT":
            subject = f"Exclusive Opportunity for {company}"
        elif decision == "QUALIFIED":
            subject = f"Great fit for {company} - Let's connect"
        else: # WARM
            subject = f"Following up on your inquiry - {company}"

        # Success Body with Neo Link
        body = f"""Hi {name},

Thank you for taking the time to share your details with us.
We’ve reviewed your information and your requirements look like a great fit 👍

To move forward quickly and give you instant updates, we’ve set up a dedicated Telegram assistant where you can:

• Get faster responses
• Share additional details
• Receive updates and next steps instantly

👉 **Join our Telegram Bot here:**
{telegram_link}

Once you join, our system will guide you automatically.

Looking forward to connecting with you.

Best regards,
The MatrixLead Team
MatrixLead AI
{os.getenv('FROM_EMAIL', 'support@matrixlead.ai')}
"""

    # REJECTION PATH: NURTURE, REVIEW, NOT_QUALIFIED, etc.
    else:
        subject = "Regarding your application with MatrixLead"
        
        body = f"""Hi {name},

Thank you for reaching out and sharing your details with us.

After reviewing the information provided, we feel that your current requirements may not be the right fit for our services at this time. Because of this, we won’t be able to move forward right now.

That said, we truly appreciate your interest, and you’re welcome to reach out again in the future if your needs change.

If you have any further questions or would like general information, feel free to say "Hi" to our assistant here:

👉 {telegram_link}

Wishing you all the best.

Kind regards,
The MatrixLead Team
MatrixLead AI
{os.getenv('FROM_EMAIL', 'support@matrixlead.ai')}
"""
    
    return {
        "subject": subject,
        "body": body
    }
