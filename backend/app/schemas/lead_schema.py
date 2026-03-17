from pydantic import BaseModel, ConfigDict
from typing import Optional
from datetime import datetime

class LeadCreate(BaseModel):
    full_name: str
    work_email: str
    phone_whatsapp: Optional[str] = None
    city: Optional[str] = None
    company_name: Optional[str] = None
    company_website: Optional[str] = None
    company_size: Optional[str] = None
    user_role: Optional[str] = None
    is_decision_maker: Optional[str] = None
    intent_requirement: Optional[str] = None
    requirement_description: Optional[str] = None
    budget_range: Optional[str] = None
    implementation_timeline: Optional[str] = None

class LeadOut(BaseModel):
    id: int
    full_name: str
    work_email: str
    phone_whatsapp: Optional[str] = None
    city: Optional[str] = None
    company_name: Optional[str] = None
    company_website: Optional[str] = None
    company_size: Optional[str] = None
    user_role: Optional[str] = None
    is_decision_maker: Optional[str] = None
    intent_requirement: Optional[str] = None
    requirement_description: Optional[str] = None
    budget_range: Optional[str] = None
    implementation_timeline: Optional[str] = None
    
    # Qualification Results
    status: str
    score: float
    created_at: datetime
    
    # Chat & Source
    telegram_chat_id: Optional[str] = None
    messages: Optional[list] = None
    source: Optional[str] = None

    # System/Computed Properties
    confidence: float = 0.0
    risk_flags: list = []
    data: dict = {}

    # Aliases for UI
    name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    company: Optional[str] = None
    website: Optional[str] = None
    budget: Optional[str] = None
    timeline: Optional[str] = None
    job_title: Optional[str] = None
    message: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)
