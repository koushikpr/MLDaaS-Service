from sqlalchemy import Column, String, DateTime, ForeignKey, Text
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import relationship
import uuid
from app.database import Base
from datetime import datetime

class Model(Base):
    __tablename__ = "models"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(255), nullable=False)
    project_id = Column(UUID(as_uuid=True), ForeignKey("projects.id"), nullable=False)
    run_id = Column(UUID(as_uuid=True), ForeignKey("runs.id"))
    description = Column(Text)
    version = Column(String(50))
    model_type = Column(String(100))
    storage_path = Column(String(500))
    meta = Column("metadata", JSONB)  # Use 'meta' as attribute name, 'metadata' as column name
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    project = relationship("Project")
    run = relationship("Run")
    user = relationship("User")

