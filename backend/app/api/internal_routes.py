from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from ..core.database import get_db, SessionLocal
from ..crud.lead_crud import update_lead_status
from ..models.lead import Lead
import os
import httpx
from datetime import datetime

router = APIRouter(prefix="/api/internal")

def get_agents_url():
    url = os.getenv("AGENTS_URL", "http://agents:8010")
    if "agents" in url:
        try:
            import socket
            socket.gethostbyname("agents")
        except:
            return "http://127.0.0.1:8010"
    return url

@router.post("/agent_result")
def agent_result(payload: dict, db: Session = Depends(get_db)):
    lead_id = payload.get("lead_id")
    decision = payload.get("decision")
    score = payload.get("score", 0.0)

    print(f"[RESULT] RECEIVED | ID: {lead_id} | DECISION: {decision} | SCORE: {score}")

    # Update Status & Score
    update_lead_status(db, lead_id, decision, score)
    
    # Trigger Sales Agent (Emailer)
    AGENTS_URL = get_agents_url()
    try:
        lead = db.query(Lead).filter(Lead.id == lead_id).first()
        if lead:
            httpx.post(
                f"{AGENTS_URL}/run/sales_followup",
                json={
                    "lead_id": lead_id,
                    "name": lead.full_name,
                    "email": lead.work_email,
                    "phone": lead.phone_whatsapp,
                    "company": lead.company_name,
                    "score": score,
                    "decision": decision
                },
                timeout=10
            )
    except Exception as e:
        print(f"Failed to trigger sales agent: {e}")

    return {"status": "ok"}

def trigger_qualification_background(lead_id: int):
    """
    Background Task: Uses its own DB session to avoid lifecycle issues.
    """
    db = SessionLocal()
    try:
        lead = db.query(Lead).filter(Lead.id == lead_id).first()
        if not lead:
            print(f"[BACKGROUND] Lead {lead_id} not found.")
            return

        enriched_message = f"""
Lead Qualification Profile:
- Full Name: {lead.full_name}
- Work Email: {lead.work_email}
- Phone/WhatsApp: {lead.phone_whatsapp}
- City: {lead.city}
- Company: {lead.company_name}
- Website: {lead.company_website}
- Company Size: {lead.company_size}
- User Role: {lead.user_role}
- Decision Maker: {lead.is_decision_maker}
- Intent: {lead.intent_requirement}
- Budget: {lead.budget_range}
- Timeline: {lead.implementation_timeline}
- Description: {lead.requirement_description}
        """.strip()

        payload = {
            "lead_id": lead.id,
            "email": lead.work_email,
            "phone": lead.phone_whatsapp,
            "name": lead.full_name,
            "company": lead.company_name,
            "city": lead.city,
            "website": lead.company_website,
            "message": enriched_message,
            "role": lead.user_role,
            "size": lead.company_size,
            "is_decision_maker": lead.is_decision_maker,
            "intent": lead.intent_requirement,
            "budget": lead.budget_range,
            "timeline": lead.implementation_timeline
        }

        AGENTS_URL = get_agents_url()
        print(f"[BACKGROUND] Triggering Agents for {lead_id} at {AGENTS_URL}...")
        response = httpx.post(
            f"{AGENTS_URL}/run/qualification",
            json=payload,
            timeout=120,
        )
        print(f"[BACKGROUND] Agents Response: {response.status_code}")
    except Exception as e:
        print(f"[BACKGROUND] Error in qualification: {e}")
    finally:
        db.close()

@router.post("/trigger_qualification/{lead_id}")
def trigger_qualification_endpoint(lead_id: int):
    """Manual trigger for debugging."""
    trigger_qualification_background(lead_id)
    return {"status": "triggered"}

@router.post("/telegram_sync")
async def telegram_sync(payload: dict, db: Session = Depends(get_db)):
    chat_id = str(payload.get("chat_id"))
    user_name = payload.get("user_name", "Telegram User")
    
    lead = db.query(Lead).filter(Lead.telegram_chat_id == chat_id).first()
    
    # Fallback search by name if not found by chat_id
    if not lead and user_name:
         lead = db.query(Lead).filter(Lead.full_name == user_name).first()

    if not lead:
        lead = Lead(
            full_name=user_name,
            work_email=f"telegram_{chat_id}@bot.io",
            source="Telegram",
            telegram_chat_id=chat_id,
            messages=[]
        )
        db.add(lead)
        db.commit()
    else:
        # Update existing lead with chat_id if missing
        if not lead.telegram_chat_id:
            lead.telegram_chat_id = chat_id
            db.commit()
    
    # Append Message if provided
    text = payload.get("text")
    sender = payload.get("sender")
    if text:
        role = "user" if sender == "user" else "assistant"
        new_msg = {
            "role": role,
            "text": text,
            "user_name": user_name if role == "user" else "Neo AI",
            "timestamp": str(datetime.utcnow())
        }
        
        current_msgs = list(lead.messages) if lead.messages else []
        current_msgs.append(new_msg)
        lead.messages = current_msgs
        db.commit()

    return {"status": "ok", "lead_id": lead.id}

@router.post("/leads/{lead_id}/message")
def append_message(lead_id: int, payload: dict, db: Session = Depends(get_db)):
    lead = db.query(Lead).filter(Lead.id == lead_id).first()
    if not lead:
        return {"error": "Lead not found"}
    
    new_msg = {
        "role": payload.get("role", "user"),
        "text": payload.get("text"),
        "timestamp": payload.get("timestamp")
    }
    
    # Initialize if None
    current_msgs = list(lead.messages) if lead.messages else []
    current_msgs.append(new_msg)
    
    # Re-assign to trigger SQLA update for JSON type
    lead.messages = current_msgs
    db.commit()
    
    return {"status": "appended", "count": len(current_msgs)}
