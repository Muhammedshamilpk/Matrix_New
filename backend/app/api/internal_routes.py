from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy.orm.attributes import flag_modified
from ..core.database import get_db
from ..crud.lead_crud import update_lead_status, create_log
from ..models.lead import Lead
import json
import os
import httpx
import re
import copy

router = APIRouter(prefix="/api/internal")


@router.post("/agent_result")
def agent_result(payload: dict, db: Session = Depends(get_db)):
    lead_id = payload.get("lead_id")
    decision = payload.get("decision")
    score = payload.get("score", 0.0)
    signals = payload.get("signals", {})
    confidence = payload.get("confidence", 0.0)
    risk_flags = payload.get("risk_flags", [])

    # Prioritize environment variable, fallback to agents (Docker)
    AGENTS_URL = os.getenv("AGENTS_URL", "http://agents:8010")

    print(f"[RESULT] RECEIVED | ID: {lead_id} | DECISION: {decision} | SCORE: {score}")

    # Update lead with confidence and risk_flags
    lead = db.query(Lead).filter(Lead.id == lead_id).first()
    if lead:
        lead.confidence = confidence
        lead.risk_flags = risk_flags
        lead.enriched = True # Mark as enriched
        
        # If signals are provided, merge them into the data for better visibility
        if signals:
            current_data = copy.deepcopy(lead.data) if lead.data else {}
            if isinstance(current_data, str):
                try: current_data = json.loads(current_data)
                except: current_data = {"raw": current_data}
            
            # Use the new structured format
            current_data["ai_analysis"] = {
                "status": decision,
                "score": f"{int(score * 100)}%",
                "confidence": f"{int(confidence * 100)}%",
                "risk_report": risk_flags
            }
            # Attach agent breakdown
            current_data["agent_signals"] = signals
            
            lead.data = current_data
            flag_modified(lead, "data") # ENSURE SQLALCHEMY DETECTS CHANGE
            
        db.commit()

    # Handle different qualification tiers with AUTOMATIC email sending
    if decision in ["HOT", "QUALIFIED", "WARM"]:
        print(f"[ACTION] AUTOMATIC TRIGGER: Sending email for {decision} lead...")
        # High and medium priority leads - send email automatically
        update_lead_status(db, lead_id, decision, score)
        
        # Extract detailed information from signals
        email_data = signals.get("email", {})
        company_data = signals.get("company", {})
        name_data = signals.get("name", {})
        message_data = signals.get("message", {})
        
        # TRIGGER AUTOMATIC EMAIL SENDING
        try:
            print(f"   -> Calling Agents Service: {AGENTS_URL}/run/sales_followup")
            response = httpx.post(
                f"{AGENTS_URL}/run/sales_followup",
                json={
                    "lead_id": lead_id,
                    "name": lead.name if lead else None,
                    "email": lead.email if lead else None,
                    "phone": lead.phone if lead else None,
                    "company": lead.company if lead else None,
                    "score": score,
                    "decision": decision,
                    "confidence": confidence,
                    # Additional context for personalization
                    "email_type": email_data.get("type"),
                    "company_size": company_data.get("size"),
                    "company_industry": company_data.get("industry"),
                    "message_intent": message_data.get("intent"),
                },
                timeout=10
            )
            print(f"   -> Response Code: {response.status_code}")
            
            # Log email sending result
            if response.status_code == 200:
                result = response.json()
                create_log(db, lead_id, "auto_email_sent", {
                    "status": result.get("status"),
                    "decision": decision,
                    "score": score,
                    "sent_by": "agent_automatic"
                })
            
        except Exception as e:
            print(f"Failed to trigger sales agent: {e}")
            create_log(db, lead_id, "auto_email_failed", {
                "error": str(e),
                "decision": decision
            })

    elif decision == "NURTURE":
        # Medium-priority leads - add to nurture campaign (no immediate email)
        update_lead_status(db, lead_id, "NURTURE", score)
        create_log(db, lead_id, "nurture_campaign_added", {
            "score": score,
            "confidence": confidence,
            "risk_flags": risk_flags
        })

    elif decision == "REVIEW":
        # Needs manual review
        update_lead_status(db, lead_id, "REVIEW", score)
        create_log(db, lead_id, "manual_review_required", {
            "score": score,
            "confidence": confidence,
            "risk_flags": risk_flags
        })
    else:
        # NOT_QUALIFIED
        update_lead_status(db, lead_id, "NOT_QUALIFIED", score)

    create_log(
        db,
        lead_id,
        "agent_result",
        {
            "decision": decision, 
            "score": score, 
            "confidence": confidence,
            "risk_flags": risk_flags,
            "signals": signals
        },
    )

    return {"status": "ok"}


@router.post("/trigger_qualification/{lead_id}")
def trigger_qualification_endpoint(lead_id: int, db: Session = Depends(get_db)):
    """
    Endpoint for manually triggering qualification from the UI.
    """
    return trigger_qualification(lead_id, db)


def trigger_qualification(lead_id: int, db: Session):
    """
    The actual qualification logic that can be called synchronously or backgrounded.
    """
    lead = db.query(Lead).filter(Lead.id == lead_id).first()
    if not lead:
        return {"error": "not found"}

    # -----------------------------
    # NORMALIZE lead.data - Handle the new structure
    # -----------------------------
    data = lead.data or {}
    if isinstance(data, str):
        try: data = json.loads(data)
        except: data = {}
    
    # Check if it's the new nested structure or the old flat one
    if "raw_details" in data:
        raw_data = data.get("raw_details", {})
    elif "submission" in data:
        raw_data = data.get("submission", {}) 
    else:
        raw_data = data # Fallback to flat if still old format
    
    if not isinstance(raw_data, dict):
        raw_data = {}

    # -----------------------------
    # Build payload with FULL CONTEXT
    # -----------------------------
    # Extract all qualification data from the form with FLEXIBLE keys
    budget = raw_data.get("budget") or raw_data.get("Budget") or ""
    timeline = raw_data.get("timeline") or raw_data.get("Timeline") or ""
    authority = raw_data.get("authority") or raw_data.get("Title") or raw_data.get("job_title", "")
    industry = raw_data.get("industry") or raw_data.get("Industry") or ""
    company_size = raw_data.get("company_size") or raw_data.get("Company Size") or ""
    website = raw_data.get("website") or raw_data.get("Website") or ""
    job_title = authority # Using authority as job_title if that's what we have
    current_solution = raw_data.get("current_solution") or raw_data.get("currentSolution") or ""
    pain_points = raw_data.get("pain_points") or raw_data.get("Key Challenges") or []
    
    # IMPROVEMENT: Try to extract website from message if empty
    base_message = raw_data.get("message") or raw_data.get("User Message", "")
    if not website and base_message:
        match = re.search(r"Website:\s*([^\n\s]+)", base_message, re.IGNORECASE)
        if match:
            website = match.group(1).strip()
            print(f"[RECOVER] Extracted website from message: {website}")
    
    print(f"[DEBUG] Extracted: Co={lead.company} | Role={job_title} | Website={website}")
    
    # If we have structured data, build a comprehensive narrative
    if budget or timeline or authority:
        enriched_message = f"""
Lead Qualification Details:
- Job Title: {job_title}
- Authority Level: {authority}
- Company Size: {company_size}
- Industry: {industry}
- Budget: {budget}
- Timeline: {timeline}
- Current Solution: {current_solution}
- Key Challenges: {', '.join(pain_points) if isinstance(pain_points, list) else pain_points}

Additional Context:
{base_message}
        """.strip()
    else:
        enriched_message = base_message or "No message provided."
    
    payload = {
        "lead_id": lead.id,
        "email": lead.email,
        "phone": lead.phone,
        "name": lead.name,
        "company": lead.company,
        "website": website,
        "message": enriched_message,  # NOW INCLUDES FULL QUALIFICATION DATA
        "role": job_title,
        "industry": industry,
        "size": company_size
    }

    # UPDATE DATA with clean nested fields for visibility
    lead.data = {
        "submission": {
            "name": lead.name,
            "email": lead.email,
            "phone": lead.phone,
            "company": lead.company,
            "website": website,
            "budget": budget,
            "source": raw_data.get("source", "unknown")
        },
        "qualification_context": {
            "job_title": job_title,
            "authority": authority,
            "company_size": company_size,
            "industry": industry,
            "timeline": timeline,
            "current_solution": current_solution,
            "pain_points": pain_points,
            "formatted_message": enriched_message
        },
        "meta": {
            "timestamp": lead.created_at.isoformat() if lead.created_at else None
        }
    }
    db.commit()

    # -----------------------------
    # Send to agents service and WAIT for response
    # -----------------------------
    # Prioritize environment variable, fallback to agents (Docker)
    AGENTS_URL = os.getenv("AGENTS_URL", "http://agents:8010")

    try:
        print(f"[TRIGGER] Calling agents for lead {lead_id}...")
        response = httpx.post(
            f"{AGENTS_URL}/run/qualification",
            json=payload,
            timeout=120,  # Increased timeout for AI processing
        )
        response.raise_for_status()
        result = response.json()
        print(f"[SUCCESS] Agents responded: {result}")
        
        create_log(db, lead_id, "qualification_triggered", payload)
        return {"status": "triggered", "result": result}
        
    except Exception as e:
        print(f"[!] Failed to trigger agent qualification: {e}")
        create_log(db, lead_id, "qualification_failed", {"error": str(e)})
        return {"status": "triggered_but_failed", "error": str(e)}


def background_lead_qualification(lead_id: int):
    """
    Background worker that creates its own session and runs the heavy AI work.
    """
    from app.core.database import SessionLocal
    db = SessionLocal()
    try:
        print(f"[BACKGROUND] Starting AI qualification for lead {lead_id}...")
        trigger_qualification(lead_id, db)
    finally:
        db.close()
