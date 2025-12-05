from sqlalchemy import Column, String, Integer, DateTime, Float, ForeignKey, JSON
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import relationship
import uuid
from app.database import Base
from datetime import datetime

class Metric(Base):
    __tablename__ = "metrics"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    run_id = Column(UUID(as_uuid=True), ForeignKey("runs.id"), nullable=False)
    step = Column(Integer, nullable=False)
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)
    metric_name = Column(String(255), nullable=False)
    metric_value = Column(Float)
    metric_type = Column(String(50))
    meta = Column("metadata", JSONB)  # Use 'meta' as attribute name, 'metadata' as column name
    
    run = relationship("Run", back_populates="metrics")

