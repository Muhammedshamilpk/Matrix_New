from sqlalchemy import Column, Integer, String, DateTime, Text
from sqlalchemy.sql import func
from app.core.database import Base

class GetStarted(Base):
    __tablename__ = "get_started"

    id = Column(Integer, primary_key=True, index=True)
    company_name = Column(String(255), nullable=True)
    email = Column(String(255), nullable=False)
    password = Column(String(255), nullable=True) # Storing hashed password likely, or could be raw depending on user intent, but will store hash for security consistency
    website = Column(String(255), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
