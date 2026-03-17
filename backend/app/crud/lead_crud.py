from sqlalchemy.orm import Session
from app.models.lead import Lead
from app.schemas.lead_schema import LeadCreate

def create_lead(db: Session, lead_in: LeadCreate):
    new_lead = Lead(
        full_name=lead_in.full_name,
        work_email=lead_in.work_email,
        phone_whatsapp=lead_in.phone_whatsapp,
        city=lead_in.city,
        company_name=lead_in.company_name,
        company_website=lead_in.company_website,
        company_size=lead_in.company_size,
        user_role=lead_in.user_role,
        is_decision_maker=lead_in.is_decision_maker,
        intent_requirement=lead_in.intent_requirement,
        requirement_description=lead_in.requirement_description,
        budget_range=lead_in.budget_range,
        implementation_timeline=lead_in.implementation_timeline
    )
    db.add(new_lead)
    db.commit()
    db.refresh(new_lead)
    return new_lead

def list_leads(db: Session):
    return db.query(Lead).all()

def update_lead_status(db: Session, lead_id: int, status: str, score: float):
    lead = db.query(Lead).filter(Lead.id == lead_id).first()
    if lead:
        lead.status = status
        lead.score = score
        db.commit()
    return lead
