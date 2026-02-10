from sqlalchemy import Column, Integer, String, Float, Text, DateTime, JSON
from sqlalchemy.sql import func
from database import Base

class AnalysisResult(Base):
    __tablename__ = "analysis_results"

    id = Column(Integer, primary_key=True, index=True)
    filename = Column(String, index=True)
    upload_timestamp = Column(DateTime(timezone=True), server_default=func.now())
    verdict = Column(String)
    confidence_score = Column(Float)
    ai_reason = Column(Text)
    flags = Column(JSON)
    analysis_type = Column(String)
