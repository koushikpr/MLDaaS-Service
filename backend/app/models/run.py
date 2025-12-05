from sqlalchemy import Column, String, Integer, DateTime, ForeignKey, JSON
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import relationship
import uuid
from app.database import Base
from datetime import datetime

class Run(Base):
    __tablename__ = "runs"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    run_id = Column(String(255), nullable=False)
    project_id = Column(UUID(as_uuid=True), ForeignKey("projects.id"), nullable=False)
    name = Column(String(255))
    status = Column(String(50), default="running")
    library = Column(String(50))
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    completed_at = Column(DateTime)
    hyperparameters = Column(JSONB)
    config = Column(JSONB)
    system_info = Column(JSONB)
    tags = Column(JSON)
    
    project = relationship("Project", back_populates="runs")
    user = relationship("User")
    metrics = relationship("Metric", back_populates="run", cascade="all, delete-orphan")

