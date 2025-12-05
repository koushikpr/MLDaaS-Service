from pydantic import BaseModel, Field
from typing import Optional, Dict, Any, List
from datetime import datetime
from uuid import UUID

class RunBase(BaseModel):
    run_id: str
    name: Optional[str] = None
    library: Optional[str] = None
    config: Optional[Dict[str, Any]] = None

class RunCreate(RunBase):
    project_id: UUID
    hyperparameters: Optional[Dict[str, Any]] = None
    system_info: Optional[Dict[str, Any]] = None

class RunUpdate(BaseModel):
    status: Optional[str] = None
    completed_at: Optional[datetime] = None
    total_logs: Optional[int] = None
    summary: Optional[Dict[str, Any]] = None

class RunResponse(RunBase):
    id: UUID
    project_id: UUID
    status: str
    created_at: datetime
    completed_at: Optional[datetime] = None
    hyperparameters: Optional[Dict[str, Any]] = None
    
    class Config:
        from_attributes = True

class RunListResponse(BaseModel):
    runs: List[RunResponse]
    total: int
    page: int
    limit: int

