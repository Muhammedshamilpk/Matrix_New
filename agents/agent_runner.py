
# agents/agent_runner.py

from fastapi import FastAPI, HTTPException, Request
from pydantic import BaseModel
import httpx, os, asyncio, sys
# Add current dir to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from typing import Dict, Any, Optional
from sales_agent import generate_followup, send_communication
from telegram_service import TelegramService

app = FastAPI(title="Agents Runner (Telegram)")

# MCP TOOL ENDPOINTS
MCP = os.getenv("MCP_URL", "http://mcp_service:9000/tools")

EMAIL_URL = f"{MCP}/email_reputation"
PHONE_URL = f"{MCP}/phone_check"
NAME_URL = f"{MCP}/name_check"
COMPANY_URL = f"{MCP}/company_enrich"
MESSAGE_URL = f"{MCP}/intent"

# Aggregation tool
AGG_URL = f"{MCP}/aggregate"


# Backend callback
BACKEND_URL = os.getenv("BACKEND_URL", "http://backend:8000")

# Initialize Telegram Service
telegram_service = TelegramService()
GROQ_API_KEY = os.getenv("GROQ_API_KEY")


class LeadIn(BaseModel):
    lead_id: int
    email: Optional[str] = None
    phone: Optional[str] = None
    name: Optional[str] = None
    company: Optional[str] = None
    website: Optional[str] = None
    message: Optional[str] = None
    role: Optional[str] = None
    industry: Optional[str] = None
    size: Optional[str] = None


def safe_json(response):
    """Return {} on error."""
    try:
        return response.json()
    except:
        return {}


@app.post("/run/qualification")
async def run_qualification(payload: LeadIn):
    print(f"[RUN] QUALIFYING LEAD {payload.lead_id} | {payload.name} ({payload.company})")
    
    # Run tools in parallel
    async with httpx.AsyncClient(timeout=45) as client:
        # Enriched company check with more context
        company_payload = {
            "company": payload.company,
            "website": payload.website,
            "role": payload.role,
            "industry": payload.industry,
            "size": payload.size
        }

        tasks = [
            client.post(EMAIL_URL, json={"email": payload.email}, timeout=20),
            client.post(PHONE_URL, json={"phone": payload.phone}, timeout=20),
            client.post(NAME_URL, json={"name": payload.name}, timeout=20),
            client.post(COMPANY_URL, json=company_payload, timeout=30),
            client.post(MESSAGE_URL, json={"message": payload.message}, timeout=20),
        ]

        responses = await asyncio.gather(*tasks, return_exceptions=True)

        # Convert to JSON results and set default scores
        signals = {
            "email": safe_json(responses[0]) if not isinstance(responses[0], Exception) else {"score": 0.5},
            "phone": safe_json(responses[1]) if not isinstance(responses[1], Exception) else {"score": 0.5},
            "name": safe_json(responses[2]) if not isinstance(responses[2], Exception) else {"score": 0.5},
            "company": safe_json(responses[3]) if not isinstance(responses[3], Exception) else {"score": 0.5},
            "message": safe_json(responses[4]) if not isinstance(responses[4], Exception) else {"score": 0.5},
        }
        
        # 2. Get Overall Score from Aggregator
        agg_payload = {"lead_id": payload.lead_id, **signals}
        try:
            agg_resp = await client.post(AGG_URL, json=agg_payload)
            agg_resp.raise_for_status()
            agg = agg_resp.json()
        except Exception as e:
            print(f"[ERROR] Aggregator Failed: {e}")
            agg = {
                "total_score": 0.5,
                "decision": "REVIEW",
                "confidence": 0.4,
                "risk_flags": ["aggregator_error"]
            }
        
        score = agg.get("total_score", 0.5)
        decision = agg.get("decision", "REVIEW")
        print(f"[OK] QUALIFICATION COMPLETE | ID: {payload.lead_id} | Score: {score} | Decision: {decision}")

        # 3. Save result to Backend (Including Confidence & Risks)
        try:
            backend_payload = {
                "lead_id": payload.lead_id,
                "decision": decision,
                "score": score,
                "confidence": agg.get("confidence", 0.5),
                "risk_flags": agg.get("risk_flags", []),
                "signals": agg_payload
            }
            print(f"[BACKEND] Sending results to {BACKEND_URL}/api/internal/agent_result")
            resp = await client.post(f"{BACKEND_URL}/api/internal/agent_result", json=backend_payload)
            resp.raise_for_status()
            print(f"[BACKEND] Lead {payload.lead_id} updated successfully.")
        except Exception as e:
            print(f"[ERROR] FAILED TO SAVE RESULTS TO BACKEND: {e}")

        return {
            "status": "OK",
            "decision": decision,
            "total_score": score,
            "signals": agg_payload
        }


@app.post("/run/sales_followup")
async def run_sales_followup(payload: dict):
    """
    Send automated follow-up via Email only.
    (Telegram does not allow initiating chats by phone number)
    """
    results = {}
    print(f"[ACTION] RUNNING SALES FOLLOWUP for Lead {payload.get('lead_id')} ({payload.get('decision')})")

    # 1. Provide Telegram Link in Email
    bot_username = os.getenv("TELEGRAM_BOT_USERNAME", "MatrixLead_Bot")
    telegram_link = f"https://t.me/{bot_username}"
    
    # Inject Telegram link into payload for email generator? 
    # For now, we assume the email template might be updated later, 
    # but we can't easily change the sales_agent.py prompt yet without editing it.
    
    # 2. Generate and send EMAIL
    email_message = await generate_followup(payload)
    if email_message:
        # Prepend Telegram invite
        # email_message["body"] += f"\n\nP.S. Chat with us on Telegram for instant support: {telegram_link}"
        
        email_result = await send_communication(email_message)
        results["email"] = email_result
        print(f"   [EMAIL] Result: {email_result.get('status')}")
    else:
        results["email"] = {"status": "skipped", "reason": "No email generated"}
        print("   [EMAIL] Skipped")
    
    # 3. Skip Direct Message (Telegram limitation)
    print(f"   [TELEGRAM] Skipped (Cannot initiate chat with phone number. User must message {bot_username} first)")
    results["telegram"] = {"status": "skipped", "reason": "Cannot initiate chat"}
    
    return {
        "lead_id": payload.get("lead_id"),
        "debug_mode": True,
        "action_taken": results
    }


@app.get("/test-send")
async def test_send(chat_id: str, msg: str = "Test message from MatrixLead!"):
    """Manual test to send a message to a specific Telegram Chat ID."""
    print(f"Testing send to {chat_id}...")
    result = telegram_service.send_message(chat_id=chat_id, text=msg)
    return result


# --------------------------------------------------------------------------------
# TELEGRAM WEBHOOK (INCOMING MESSAGES)
# --------------------------------------------------------------------------------

@app.post("/telegram_webhook")
async def handle_telegram_webhook(request: Request):
    """Handle incoming Telegram updates."""
    try:
        update = await request.json()
        print(f"📩 Telegram Update: {update}")
        
        if "message" in update:
            msg = update["message"]
            chat_id = msg.get("chat", {}).get("id")
            text = msg.get("text", "")
            first_name = msg.get("from", {}).get("first_name", "there")
            
            if chat_id and text:
                print(f"🌟 Message from {first_name} ({chat_id}): {text}")
                
                # Send typing status (just immediately reply for now)
                # telegram_service.send_message(chat_id, "Typing...")
                
                # Trigger AI
                asyncio.create_task(handle_ai_chat(str(chat_id), text, first_name))
                
    except Exception as e:
        print(f"❌ Webhook Error: {e}")
        
    return {"status": "ok"}


async def handle_ai_chat(chat_id: str, user_message: str, user_name: str):
    """Generate a logical AI response."""
    from groq import Groq
    print(f"🤖 AI Task Started for Chat ID {chat_id}...")
    
    # 1. Context (We don't have lead_id, so use generic context)
    company = "your business"
    
    # 2. Build AI Prompt
    system_prompt = f"""
    You are 'Neo', the AI Growth Specialist for MatrixLead.ai.
    You are chatting with {user_name} on Telegram.

    YOUR GOAL: 
    To qualify this lead by politely asking for their Company Name and Role if not known.
    Once qualified, persuade them to book a demo.

    PERSONA:
    - Professional but witty (like a helpful tech expert).
    - Concise (Telegram style, short messages).
    - Use emojis sparingly but effectively 🚀.

    KNOWLEDGE BASE:
    - MatrixLead automates sales outreach using AI Agents.
    - We now support Telegram Bots 🤖 (just like you!), WhatsApp, and Email.
    - Pricing: Startup ($499/mo), Growth ($999/mo).
    - Booking Link: https://calendly.com/matrixlead

    INSTRUCTIONS:
    - If they say "Hi", ask how you can help scale their sales today.
    - If they ask about features, highlight our NEW Telegram Bot integration.
    - If they seem interested, ask "Would you like to see a live demo?"
    """

    try:
        # 3. Generate Response
        client = Groq(api_key=GROQ_API_KEY)
        completion = client.chat.completions.create(
            model="llama-3.1-8b-instant",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_message}
            ],
            temperature=0.7,
            max_tokens=256
        )
        ai_reply = completion.choices[0].message.content

        # 4. Send Reply
        telegram_service.send_message(chat_id=chat_id, text=ai_reply)
        print(f"📤 AI Reply Sent to {chat_id}")

    except Exception as e:
        print(f"❌ AI Chat Error: {type(e).__name__}: {str(e)}")
        try:
            telegram_service.send_message(chat_id=chat_id, text="I'm sorry, I'm having a technical glitch. I'll get back to you shortly!")
        except:
            pass

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8010)
