from fastapi import APIRouter, Depends, BackgroundTasks, HTTPException
from sqlalchemy.orm import Session
from ..schemas.lead_schema import LeadCreate, LeadOut
from ..crud.lead_crud import create_lead, list_leads
from ..core.database import get_db
from ..models.lead import Lead
import httpx
import os

router = APIRouter(prefix="/api")

@router.post("/leads", response_model=LeadOut)
def create_new_lead(lead: LeadCreate, background_tasks: BackgroundTasks, db: Session = Depends(get_db)):
    
    # 1. Create the Lead
    print(f"[API] Received submission for {lead.full_name}")
    try:
        new_lead = create_lead(db, lead)
        print(f"[API] Created lead ID: {new_lead.id}")
    except Exception as e:
        print(f"[API] CRUD ERROR: {e}")
        raise HTTPException(status_code=500, detail=str(e))
    
    # 2. Trigger Qualification in the BACKGROUND
    from app.api.internal_routes import trigger_qualification_background
    background_tasks.add_task(trigger_qualification_background, new_lead.id)
    print(f"[ASYNC] Qualification tasked for lead {new_lead.id}")
    
    return new_lead

@router.get("/leads", response_model=list[LeadOut])
def get_all_leads(db: Session = Depends(get_db)):
    return list_leads(db)

@router.post("/leads/{lead_id}/send-email")
def send_email_to_lead(lead_id: int, db: Session = Depends(get_db)):
    lead = db.query(Lead).filter(Lead.id == lead_id).first()
    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found")
    
    default_url = "http://agents:8010"
    try:
        import socket
        socket.gethostbyname("agents")
    except:
        default_url = "http://127.0.0.1:8010"

    AGENTS_URL = os.getenv("AGENTS_URL", default_url)
    
    try:
        response = httpx.post(
            f"{AGENTS_URL}/run/sales_followup",
            json={
                "lead_id": lead.id,
                "name": lead.full_name,
                "email": lead.work_email,
                "company": lead.company_name,
                "score": lead.score or 0.0,
                "decision": lead.status or "NEW"
            },
            timeout=15
        )
        return response.json()
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Agent unreachable: {str(e)}")
