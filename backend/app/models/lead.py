from sqlalchemy import (
    Column, Integer, String, Text, DateTime, JSON, Float
)
from datetime import datetime
from sqlalchemy.orm import relationship
from app.core.database import Base

class Lead(Base):
    __tablename__ = "leads"

    # Core Identifiers
    id = Column(Integer, primary_key=True, index=True)
    
    # 1. Personal & Contact Details
    full_name = Column(String(200), nullable=False)
    work_email = Column(String(200), nullable=False)
    phone_whatsapp = Column(String(100), nullable=True)
    city = Column(String(100), nullable=True)
    
    # 2. Company Details
    company_name = Column(String(200), nullable=True)
    company_website = Column(String(500), nullable=True)
    company_size = Column(String(100), nullable=True)
    
    # 3. Role & Authority
    user_role = Column(String(200), nullable=True)
    is_decision_maker = Column(String(50), nullable=True)
    
    # 4. Requirement / Intent
    intent_requirement = Column(String(200), nullable=True)
    requirement_description = Column(Text, nullable=True)
    
    # 5. Budget & Timeline
    budget_range = Column(String(100), nullable=True)
    implementation_timeline = Column(String(100), nullable=True)

    # --- System Columns for Qualification (Essential) ---
    status = Column(String(50), default="NEW")  # Stores HOT, QUALIFIED, WARM etc.
    score = Column(Float, default=0.0)         # Stores the AI score (0-100%)
    created_at = Column(DateTime, default=datetime.utcnow)

    # --- Telegram & Chat Support ---
    telegram_chat_id = Column(String(100), nullable=True)
    messages = Column(JSON, nullable=True)
    source = Column(String(100), nullable=True)

    # Relationship to logs (needed for internal processes)
    logs = relationship("Log", back_populates="lead", cascade="all, delete-orphan")

    # Backward compatibility aliases for Frontend
    @property
    def name(self): return self.full_name
    @property
    def email(self): return self.work_email
    @property
    def phone(self): return self.phone_whatsapp
    @property
    def company(self): return self.company_name
    @property
    def website(self): return self.company_website
    @property
    def budget(self): return self.budget_range
    @property
    def timeline(self): return self.implementation_timeline
    @property
    def job_title(self): return self.user_role
    @property
    def message(self): return self.requirement_description
    
    # Placeholders for removed system columns
    @property
    def data(self): return {}
    @property
    def confidence(self): return 0.0
    @property
    def risk_flags(self): return []
    @property
    def enriched(self): return True

# Ensure Log is imported for relationship resolution
from app.models.log import Log
