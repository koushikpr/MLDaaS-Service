from pydantic import BaseModel, Field, ConfigDict
from typing import Optional, Dict, Any
from datetime import datetime
from uuid import UUID

class ModelBase(BaseModel):
    model_config = ConfigDict(protected_namespaces=())
    
    name: str
    description: Optional[str] = None
    version: Optional[str] = None
    model_type: Optional[str] = None
    storage_path: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = Field(None, alias="meta", serialization_alias="metadata")

class ModelCreate(ModelBase):
    project_id: UUID
    run_id: Optional[UUID] = None
    
    class Config:
        populate_by_name = True

class ModelUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    version: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = Field(None, alias="meta", serialization_alias="metadata")
    
    class Config:
        populate_by_name = True

class ModelResponse(ModelBase):
    id: UUID
    project_id: UUID
    run_id: Optional[UUID] = None
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True
        populate_by_name = True

