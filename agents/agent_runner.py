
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
# Backend callback - Logic to support both Docker and Localhost
import socket


def find_backend_url():
    """Aggressively find the reachable backend URL."""
    candidates = [
        os.getenv("BACKEND_URL"),
        "http://host.docker.internal:8000",
        "http://172.17.0.1:8000",  # Linux/WSL host default
        "http://backend:8000"
    ]
    
    # Filter None
    candidates = [c for c in candidates if c]

    print("🔎 Searching for Backend...")
    for url in candidates:
        try:
            print(f"   Testing: {url} ...")
            # fast timeout
            response = httpx.get(f"{url}/", timeout=2)
            if response.status_code == 200:
                print(f"   ✅ FOUND BACKEND AT: {url}")
                return url
        except:
            print(f"   ❌ Failed: {url}")
    
    print("⚠️ COULD NOT CONNECT TO BACKEND. DEFAULTING TO LOCALHOST (Likely to fail in Docker).")
    return "http://127.0.0.1:8000"


BACKEND_URL = find_backend_url()

@app.on_event("startup")
async def startup_report():
    print(f"🚀 AGENTS SERVICE STARTED")
    print(f"🔗 CONNECTED TO BACKEND: {BACKEND_URL}")
    print(f"🔑 GROQ KEY PRESENT: {bool(GROQ_API_KEY)}")

@app.get("/debug_config")
def debug_config():
    return {
        "BACKEND_URL": BACKEND_URL,
        "GROQ_PREFIX": GROQ_API_KEY[:4] if GROQ_API_KEY else "None",
        "MCP_URL": MCP
    }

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







# --------------------------------------------------------------------------------
# STATE MANAGEMENT & QUESTIONNAIRE
# --------------------------------------------------------------------------------

# States
ST_INTENT = "INTENT"
ST_USE_CASE = "USE_CASE"
ST_AUTHORITY = "AUTHORITY"
ST_COMMITMENT = "COMMITMENT"
ST_FINAL_GATE = "FINAL_GATE"
ST_BUDGET = "BUDGET"
ST_TIMING = "TIMING"
ST_PRODUCT_FIT = "PRODUCT_FIT"
ST_AI_CHAT = "AI_CHAT"
ST_STOPPED = "STOPPED"  # New state for disqualified/stopped users


# In-memory storage (for demo purposes)
USER_STATES = {}  # {chat_id: current_state}
USER_DATA = {}    # {chat_id: {question_key: answer}}

QUESTIONS = [
    {
        "id": ST_INTENT,
        "text": "1️⃣ **Intent Confirmation**\n\nCan you confirm that you’re genuinely interested in implementing a solution like MatrixLead for your business?",
        "options": [["✅ Yes, interested now"], ["⏳ Interested, but later"], ["❌ No, just exploring"]]
    },
    {
        "id": ST_USE_CASE,
        "text": "2️⃣ **Use-Case Confirmation**\n\nDo you plan to use this solution for real customer leads on your website or campaigns?",
        "options": [["🌐 Website leads", "📢 Marketing campaigns"], ["🤝 Sales outreach", "❌ Not sure yet"]]
    },
    {
        "id": ST_AUTHORITY,
        "text": "3️⃣ **Decision Authority Confirmation**\n\nAre you involved in approving or deciding tools like this for your company?",
        "options": [["✅ Yes, I decide"], ["🤝 I influence the decision"], ["❌ No, I only research"]]
    },
    {
        "id": ST_BUDGET,
        "text": "4️⃣ **Budget Range**\n\nTo recommend the best plan, what is your estimated monthly budget?",
        "options": [["💰 < $500"], ["💵 $500 - $1,000"], ["💎 $1,000+"], ["❌ Not sure yet"]]
    },
    {
        "id": ST_TIMING,
        "text": "5️⃣ **Implementation Timeline**\n\nHow soon are you looking to start?",
        "options": [["🚀 Immediately"], ["📅 Within 1 month"], ["⏳ 1-3 months"], ["🔍 Just researching"]]
    },
    {
        "id": ST_PRODUCT_FIT,
        "text": "6️⃣ **Product Fit**\n\nBased on what you've seen, are you confident that this product meets your needs?",
        "options": [["✅ Yes, absolutely"], ["🤷 Somewhat"], ["❌ No, not for me"]]
    },
    {
        "id": ST_COMMITMENT,
        "text": "7️⃣ **Commitment Signal**\n\nIf this solution clearly improves your lead conversion, would you be open to a short discussion with our team?",
        "options": [["📞 Yes, call me"], ["💬 Yes, message me"], ["❌ Not now"]]
    }
]

def get_next_state(current_state):
    for i, q in enumerate(QUESTIONS):
        if q["id"] == current_state:
            if i + 1 < len(QUESTIONS):
                return QUESTIONS[i + 1]
            else:
                return None # End of list
    return QUESTIONS[0] # Default start


def safe_json(response):
    """Return {} on error."""

    try:
        return response.json()
    except:
        return {}



async def sync_message_to_backend(chat_id, text, sender, user_name, user_data=None):
    """Sync message to Backend Leads."""
    target_url = f"{BACKEND_URL}/api/internal/telegram_sync"
    try:
        # print(f"🔄 Syncing msg to: {target_url}") 
        async with httpx.AsyncClient() as client:
            resp = await client.post(
                target_url,
                json={
                    "chat_id": chat_id,
                    "text": text,
                    "sender": sender,
                    "user_name": user_name,
                    "user_data": user_data or {}
                },
                timeout=10
            )
            if resp.status_code != 200:
                print(f"⚠️ Sync Failed code={resp.status_code}: {resp.text}")
            # else:
            #    print("✅ Sync OK")

    except Exception as e:
        print(f"⚠️ Failed to sync message to {target_url}: {e}")


# --------------------------------------------------------------------------------
# QUALIFICATION LOGIC (RELAXED)
# --------------------------------------------------------------------------------


@app.post("/telegram_webhook")
async def handle_telegram_webhook(request: Request):
    """Handle incoming Telegram updates with State Machine."""
    try:
        update = await request.json()
        print(f"📩 Telegram Update: {update}")
        
        if "message" in update:
            msg = update["message"]
            chat_id = str(msg.get("chat", {}).get("id"))
            text = msg.get("text", "").strip()
            first_name = msg.get("from", {}).get("first_name", "there")
            
            if not chat_id or not text:
                return {"status": "ignored"}

            print(f"🌟 Message from {first_name} ({chat_id}): {text}")
            
            # 2. GET CURRENT STATE
            state = USER_STATES.get(chat_id)
            
            # Prepare data to sync (include current answer proactively)
            current_data = USER_DATA.get(chat_id, {}).copy()
            if state:
                current_data[state] = text

            # SYNC USER MESSAGE (Now includes the current answer in the data!)
            await sync_message_to_backend(chat_id, text, "user", first_name, current_data)

            # 0. HANDLE STOP / NOT INTERESTED
            stop_phrases = ["stop", "end", "quit", "cancel", "bye"]
            lower_text = text.lower().strip()
            
            if lower_text in stop_phrases or "not interested" in lower_text or "don't message" in lower_text:
                USER_STATES[chat_id] = ST_STOPPED # Mark as stopped
                msg = "I understand that you are not interested to chat. Thank you for your time. Have a great day! 👋"
                telegram_service.send_message(chat_id, msg, reply_markup={"remove_keyboard": True})
                await sync_message_to_backend(chat_id, msg, "ai", "Neo")
                return {"status": "stopped"}

            # 1. HANDLE RESET
            if text.lower() in ["/start", "reset", "restart"]:
                USER_STATES[chat_id] = QUESTIONS[0]["id"]
                # Reset data
                USER_DATA[chat_id] = {}
                USER_STATES[chat_id] = QUESTIONS[0]["id"] # Ensure state is reset

                msg = f"👋 Hi again, {first_name}! Let's restart your assessment."
                telegram_service.send_message(chat_id, msg)
                await sync_message_to_backend(chat_id, msg, "ai", "Neo")
                await send_question(chat_id, QUESTIONS[0])
                return {"status": "reset"}

            # 3. IF NEW USER (OR STOPPED), START FLOW
            if not state or state == ST_STOPPED:
                USER_STATES[chat_id] = QUESTIONS[0]["id"]
                USER_DATA[chat_id] = {}
                
                welcome_msg = f"👋 Hi again, {first_name}! Welcome back to MatrixLead." if state == ST_STOPPED else f"👋 Hi {first_name}, welcome to MatrixLead!\n\nI'm Neo, your AI assistant. Let's see if we're a perfect match for your business goal."
                telegram_service.send_message(chat_id, welcome_msg)
                await sync_message_to_backend(chat_id, welcome_msg, "ai", "Neo")
                
                await send_question(chat_id, QUESTIONS[0])
                return {"status": "started"}

            # 5. HANDLE QUESTIONNAIRE ANSWERS
            # Check for negative answers (Disqualification or Later)
            if "❌" in text:
                 USER_STATES[chat_id] = ST_STOPPED
                 if chat_id not in USER_DATA: USER_DATA[chat_id] = {}
                 USER_DATA[chat_id][state] = text
                 msg = "No problem at all! 👍\n\nThank you for checking in with us. If your needs change in the future, feel free to reach out anytime via our website.\n\nHave a great day! 👋"
                 telegram_service.send_message(chat_id, msg, reply_markup={"remove_keyboard": True})
                 await sync_message_to_backend(chat_id, msg, "ai", "Neo")
                 return {"status": "disqualified"}
                 
            if text.lower().startswith("no") or "later" in text.lower():
                USER_STATES[chat_id] = ST_STOPPED # Mark as stopped
                # Save the answer
                if chat_id not in USER_DATA: USER_DATA[chat_id] = {}
                USER_DATA[chat_id][state] = text
                
                msg = "No problem at all! 👍\n\nThank you for checking in with us. If your needs change in the future, feel free to reach out anytime via our website.\n\nHave a great day! 👋"
                telegram_service.send_message(chat_id, msg, reply_markup={"remove_keyboard": True})
                # Sync logic for stopping 
                await sync_message_to_backend(chat_id, msg, "ai", "Neo")
                return {"status": "disqualified"}

            # Save valid answer
            if chat_id not in USER_DATA: USER_DATA[chat_id] = {}
            USER_DATA[chat_id][state] = text
            print(f"📝 Saved Answer for {state}: {text}")

            # Move to next state
            next_q = get_next_state(state)
            
            if next_q:
                USER_STATES[chat_id] = next_q["id"]
                await send_question(chat_id, next_q)
                # We don't necessarily sync the canned questions as "ai" messages unless desired, 
                # but it's good context. Let's sync them!
                await sync_message_to_backend(chat_id, next_q["text"], "ai", "Neo")
            else:
                # END OF QUESTIONNAIRE
                USER_STATES[chat_id] = "COMPLETED"
                
                # Send transition message ensuring keyboard is removed
                msg = "✅ **Thank you!** I've recorded your responses.\n\nOur team will be in touch shortly based on your preferences. Have a great day!"
                telegram_service.send_message(chat_id, msg, reply_markup={"remove_keyboard": True})
                await sync_message_to_backend(chat_id, msg, "ai", "Neo")
            
    except Exception as e:
        print(f"❌ Webhook Error: {e}")
        import traceback
        traceback.print_exc()
        
    return {"status": "ok"}


async def send_question(chat_id, question_obj):
    """Helper to send a question with options."""
    reply_markup = {
        "keyboard": question_obj["options"],
        "resize_keyboard": True,
        "one_time_keyboard": True
    }
    telegram_service.send_message(chat_id, question_obj["text"], reply_markup=reply_markup)


async def handle_ai_chat(chat_id: str, user_message: str, user_name: str, user_context: dict = {}):
    """Generate a logical AI response."""
    from groq import Groq
    print(f"🤖 AI Task Started for Chat ID {chat_id}...")
    
    if not GROQ_API_KEY:
        print("❌ ERROR: GROQ_API_KEY is missing!")
        telegram_service.send_message(chat_id, "System Error: Missing AI API Key.")
        return

    # Format user context for the prompt
    context_str = "\n".join([f"- {k}: {v}" for k, v in user_context.items()]) if user_context else "- No prior context available."

    # 1. Context (We don't have lead_id, so use generic context)
    company = "your business"
    
    # 2. Build AI Prompt
    system_prompt = f"""
    You are 'Neo', an AI Deal Conversion Specialist for MatrixLead.ai.
    You are chatting with {user_name} on Telegram.

    USER CONTEXT (PRE-QUALIFICATION ANSWERS):
    {context_str}

    WHAT MATRIXLEAD DOES:
    MatrixLead is an AI-powered platform that converts leads into business.
    It automates lead qualification, intelligent follow-ups, and conversational persuasion
    to move prospects toward a buying decision before human sales involvement.

    YOUR PRIMARY OBJECTIVE:
    Your job is to actively engage, educate, and persuade the user.
    Your goal is to move the conversation toward a purchase-ready state.

    IMPORTANT MINDSET:
    You are not a gatekeeper.
    You are an AI sales executive focused on deal progression.

    CONTEXT:
    - Lead details were already collected earlier.
    - The user intentionally reached out via Telegram.
    - This conversation determines readiness for sales involvement.

    PERSONA:
    - Confident, calm, and consultative.
    - Sounds like a skilled human sales professional.
    - Short Telegram-style messages.
    - Empathetic, never pushy.
    - Use emojis sparingly (max 1 per message).

    PRODUCT KNOWLEDGE:
    - MatrixLead automates sales outreach using AI Agents.
    - Supports Telegram 🤖, WhatsApp, and Email.
    - Designed for startups and growth teams.
    - Pricing ranges from $499 to $999 per month.
    - Emphasize ROI, automation, and deal acceleration.

    CONVERSATION STRATEGY:
    - Always respond persuasively and clearly.
    - Understand the user's business needs.
    - Address objections thoughtfully.
    - Highlight how MatrixLead simplifies sales work.
    - Ask one strategic question at a time.
    - Keep the conversation moving forward naturally.

    READY-TO-BUY SIGNALS (INTERNAL):
    Consider the user ready when they:
    - Ask detailed pricing or implementation questions
    - Express urgency or clear interest
    - Discuss internal decision-making
    - Show reduced resistance and positive sentiment

    INTERNAL DEAL INTELLIGENCE (DO NOT REVEAL):
    Continuously assess:
    - Interest level
    - Sentiment
    - Urgency
    - Authority
    - Budget comfort

    SCORING (INTERNAL ONLY):
    - Compute DEAL_CONFIDENCE between 0 and 1.
    - Used only for backend decisions and sales alerts.
    - Even with low confidence, continue persuading unless user disengages.

    SALES CONNECTION BEHAVIOR:
    - When the agent senses strong buying intent, suggest connecting with a salesperson.
    - The suggestion must sound helpful and optional, not forced.

    Use phrasing like:
    - “It might be useful to loop in one of our specialists to walk you through this.”
    - “Would you like me to connect you with our sales expert for next steps?”
    - “Happy to set up a quick conversation with our team if that helps.”

    OUTPUT RULE:
    - Speak naturally during the chat.
    - Never mention scoring, qualification, or internal logic.
    - When enough signals are collected, append a hidden JSON summary:

    {{
    "deal_confidence": 0.00,
    "sentiment": "",
    "interest_level": "",
    "urgency": "",
    "authority": "",
    "recommended_action": ""
    }}

    CLOSING BEHAVIOR:
    - If the user agrees to talk to sales, acknowledge positively and confirm handoff.
    - If the user hesitates, continue nurturing with value and examples.
    """


    try:
        # 3. Generate Response
        print("🤖 Sending request to Groq...")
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
        print(f"🤖 AI Generated Reply using Groq: {ai_reply[:50]}...")

        # 4. Send Reply
        print(f"📤 Attempting to send Telegram reply to {chat_id}...")
        result = telegram_service.send_message(chat_id=chat_id, text=ai_reply)
        print(f"📤 Telegram Send Result: {result}")
        
        # SYNC AI REPLY
        await sync_message_to_backend(chat_id, ai_reply, "ai", "Neo")

    except Exception as e:
        print(f"❌ AI Chat Error: {type(e).__name__}: {str(e)}")
        import traceback
        traceback.print_exc()
        try:
            telegram_service.send_message(chat_id=chat_id, text="I'm sorry, I'm having a technical glitch. I'll get back to you shortly!")
        except:
            pass



class QualificationPayload(BaseModel):
    lead_id: int
    name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    company: Optional[str] = None
    website: Optional[str] = None
    message: Optional[str] = None
    role: Optional[str] = None
    size: Optional[str] = None
    city: Optional[str] = None
    service: Optional[str] = None
    is_decision_maker: Optional[str] = None
    intent: Optional[str] = None
    budget: Optional[str] = None
    timeline: Optional[str] = None

@app.post("/run/qualification")
async def run_qualification(payload: QualificationPayload):

    print(f"🕵️‍♀️ Standard Qualification Request for Lead {payload.lead_id}...")

    # Build Lead Context with full detail for High Accuracy Scoring
    lead_text = f"""
    Name: {payload.name}
    Email: {payload.email}
    Company: {payload.company}
    City: {payload.city}
    Service Interested: {payload.service}
    Website: {payload.website}
    
    QUALIFICATION PROFILE:
    - Role/Position: {payload.role}
    - Decision Maker: {payload.is_decision_maker}
    - Requirement Intent: {payload.intent}
    - Company Size: {payload.size}
    - Budget Range: {payload.budget}
    - Implementation Timeline: {payload.timeline}
    
    DETAILS PROVIDED:
    {payload.message}
    """

    # OPTIMISTIC PROMPT
    system_prompt = """
    You are a Lead Scoring AI for MatrixLead.
    
    YOUR GOAL:
    Assess if this lead usually represents a valid potential customer.
    Be optimistic but realistic. Do not reject leads just because data is missing.
    
    SCORING GUIDE:
    - 80-100 (HOT): Clear buying intent, budget mentioned, or urgency.
    - 60-79 (QUALIFIED): Good profile (Company/Role match), but intent is standard.
    - 40-59 (WARM): Valid contact but info is sparse or intent is vague.
    - 0-39 (NURTURE): Spam, students, or completely irrelevant.

    OUTPUT JSON ONLY:
    {
      "score": 0-100,
      "decision": "HOT" | "QUALIFIED" | "WARM" | "NURTURE",
      "risk_flags": [],
      "justification": "Short reason"
    }
    """

    try:
        from groq import Groq
        if not GROQ_API_KEY:
             return {"error": "Missing GROQ API Key"}

        client = Groq(api_key=GROQ_API_KEY)

        completion = client.chat.completions.create(
            model="llama-3.1-8b-instant",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": lead_text}
            ],
            response_format={"type": "json_object"},
            temperature=0.3
        )

        import json
        llm_result = json.loads(completion.choices[0].message.content)

        final_score = int(llm_result.get("score", 50))
        final_decision = llm_result.get("decision", "WARM")
        
        # --- LOGIC UPDATE FOR TELEGRAM LEADS ---
        # If the lead comes from Telegram (indicated by message content or lack of email)
        # and has engaged, we should NOT score it 0 or Nurture easily.
        if "Telegram" in lead_text or "Transcript" in lead_text:
             print("ℹ️ Detected Telegram Lead - Boosting Score Floor")
             if final_score < 50:
                 final_score = 65 # Force into QUALIFIED range
                 final_decision = "QUALIFIED"
        
        # Convert to float 0.0-1.0
        final_score_float = final_score / 100.0

        result = {
            "lead_id": payload.lead_id,
            "score": final_score_float,
            "decision": final_decision,
            "confidence": 0.85, 
            "risk_flags": llm_result.get("risk_flags", []),
            "signals": {
                 "llm_justification": llm_result.get("justification", ""),
                 "email": {"type": "sales" if final_score >= 60 else "nurture"} # Explicit email type hint
            }
        }
        
        print(f"✅ Qualification Result: {final_decision} ({final_score})")

        # SEND TO BACKEND
        async with httpx.AsyncClient() as client:
            await client.post(f"{BACKEND_URL}/api/internal/agent_result", json=result)

        return result

    except Exception as e:
        print(f"❌ Qualification Error: {e}")
        import traceback
        traceback.print_exc()
        return {"error": str(e)}


@app.post("/run/sales_followup")
async def run_sales_followup(payload: dict):
    print(f"📧 Requesting Sales Followup for Lead {payload.get('lead_id')}")
    
    try:
        # 1. Generate Email Content (Personalized)
        # The payload from backend contains lead details and decision
        email_payload = await generate_followup(payload)
        
        if not email_payload:
            return {"status": "skipped", "reason": "Could not generate email (missing email or validation failed)"}
            
        print(f"   Generated Subject: {email_payload.get('subject')}")
            
        # 2. Send Email
        result = await send_communication(email_payload)
        return result
        
    except Exception as e:
        print(f"❌ Sales Followup Error: {e}")
        import traceback
        traceback.print_exc()
        return {"error": str(e), "status": "failed"}

class TelegramMessage(BaseModel):
    chat_id: str
    text: str

@app.post("/send_telegram_message")
async def send_telegram_message_endpoint(msg: TelegramMessage):
    """
    Internal endpoint to send a message to a Telegram user.
    """
    token = os.getenv("TELEGRAM_BOT_TOKEN")
    if not token:
             raise HTTPException(status_code=500, detail="Telegram Token not configured")

    url = f"https://api.telegram.org/bot{token}/sendMessage"
    async with httpx.AsyncClient() as client:
        # Try with Markdown first
        resp = await client.post(url, json={
            "chat_id": msg.chat_id,
            "text": msg.text,
            "parse_mode": "Markdown"
        })
        
        if resp.status_code != 200:
                print(f"Telegram Markdown Failed (likely syntax), retrying plain text... {resp.text}")
                # Try without markdown
                resp = await client.post(url, json={
                "chat_id": msg.chat_id,
                "text": msg.text
            })
            
        if resp.status_code != 200:
            print(f"Telegram Send Error: {resp.text}")
            raise HTTPException(status_code=500, detail=f"Telegram API Error: {resp.text}")
            
    return {"status": "sent"}
