# from sqlalchemy.orm import Session
# from ..models.lead import Lead
# from ..schemas.lead_schema import LeadCreate

# def create_lead(db: Session, lead_in: LeadCreate):
#     lead = Lead(
#         name=lead_in.name,
#         email=lead_in.email,
#         phone=lead_in.phone,
#         company=lead_in.company,
#         budget=lead_in.budget,
#         source=lead_in.source,
#         data=lead_in.data
#     )
#     db.add(lead)
#     db.commit()
#     db.refresh(lead)
#     return lead

# def list_leads(db: Session):
#     return db.query(Lead).all()


from sqlalchemy.orm import Session
from app.models.lead import Lead
from app.models.log import Log
from app.schemas.lead_schema import LeadCreate


# -----------------------------
# CREATE NEW LEAD
# -----------------------------
def create_lead(db: Session, lead: LeadCreate):
    # Auto-extract all fields from data if not provided at top level
    budget = lead.budget
    source = lead.source
    website = lead.website
    job_title = lead.job_title
    industry = lead.industry
    company_size = lead.company_size
    timeline = lead.timeline
    authority = lead.authority
    current_solution = lead.current_solution
    
    raw_data = lead.data if isinstance(lead.data, dict) else {}
    
    # Fallback to data content if top-level is empty
    if not budget: budget = raw_data.get("budget")
    if not source: source = raw_data.get("source")
    if not website: website = raw_data.get("website") or raw_data.get("Website")
    if not job_title: job_title = raw_data.get("job_title") or raw_data.get("jobTitle")
    if not industry: industry = raw_data.get("industry")
    if not company_size: company_size = raw_data.get("company_size")
    if not timeline: timeline = raw_data.get("timeline")
    if not authority: authority = raw_data.get("authority")
    if not current_solution: current_solution = raw_data.get("current_solution") or raw_data.get("currentSolution")

    # PRETTIFY the raw data structure for easy reading in DB client
    formatted_data = {
        "submission": {
            "name": lead.name,
            "email": lead.email,
            "phone": lead.phone,
            "company": lead.company,
            "website": website,
            "job_title": job_title,
            "industry": industry,
            "company_size": company_size,
            "timeline": timeline,
            "authority": authority,
            "current_solution": current_solution,
            "budget": budget,
            "source": source
        },
        "raw_details": raw_data
    }

    new_lead = Lead(
        name=lead.name,
        email=lead.email,
        phone=lead.phone,
        company=lead.company,
        website=website,
        job_title=job_title,
        industry=industry,
        company_size=company_size,
        timeline=timeline,
        authority=authority,
        current_solution=current_solution,
        budget=budget,
        source=source,
        data=formatted_data
    )
    db.add(new_lead)
    db.commit()
    db.refresh(new_lead)
    return new_lead


# -----------------------------
# LIST ALL LEADS
# -----------------------------
def list_leads(db: Session):
    return db.query(Lead).all()


# -----------------------------
# UPDATE LEAD STATUS + SCORE
# -----------------------------
def update_lead_status(db: Session, lead_id: int, status: str, score: float):
    lead = db.query(Lead).filter(Lead.id == lead_id).first()
    if not lead:
        return None
    
    lead.status = status
    lead.score = score
    db.commit()
    return lead


# -----------------------------
# CREATE LOG ENTRY
# -----------------------------
def create_log(db: Session, lead_id: int, action: str, details: dict):
    log = Log(
        lead_id=lead_id,
        action=action,
        details=details
    )
    db.add(log)
    db.commit()
    return log


# -----------------------------
# GET LEAD LOGS
# -----------------------------
def get_lead_logs(db: Session, lead_id: int):
    return db.query(Log).filter(Log.lead_id == lead_id).order_by(Log.timestamp.asc()).all()
