from pydantic import BaseModel, Field
from typing import Optional, Dict, Any, List
from datetime import datetime
from uuid import UUID

class MetricBase(BaseModel):
    step: int
    metric_name: str
    metric_value: Optional[float] = None
    metric_type: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = Field(None, alias="meta", serialization_alias="metadata")

class MetricCreate(MetricBase):
    run_id: UUID
    
    class Config:
        populate_by_name = True

class MetricResponse(MetricBase):
    id: UUID
    run_id: UUID
    timestamp: datetime
    
    class Config:
        from_attributes = True
        populate_by_name = True

class MetricListResponse(BaseModel):
    metrics: List[MetricResponse]
    total: int
    page: int
    limit: int

