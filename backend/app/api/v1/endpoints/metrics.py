from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from uuid import UUID

from app.database import get_db
from app.schemas.metric import MetricCreate, MetricResponse, MetricListResponse
from app.models.metric import Metric
from app.models.run import Run
from app.api.deps import get_current_user, get_user_id_for_query
from app.models.user import User

router = APIRouter()

@router.post("/metrics", response_model=MetricResponse, status_code=201)
async def create_metric(
    metric: MetricCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Create a new metric"""
    # Verify run exists (and belongs to user if auth enabled)
    query = db.query(Run).filter(Run.id == metric.run_id)
    
    user_id = get_user_id_for_query(current_user)
    if user_id:
        query = query.filter(Run.user_id == user_id)
    
    run = query.first()
    
    if not run:
        raise HTTPException(status_code=404, detail="Run not found")
    
    # Map metadata to meta for the model (SQLAlchemy uses 'meta', API uses 'metadata')
    metric_data = metric.model_dump(by_alias=True)  # This will use 'meta' as the key
    db_metric = Metric(**metric_data)
    db.add(db_metric)
    db.commit()
    db.refresh(db_metric)
    return db_metric

@router.get("/metrics", response_model=MetricListResponse)
async def list_metrics(
    run_id: Optional[UUID] = Query(None),
    metric_name: Optional[str] = Query(None),
    page: int = Query(1, ge=1),
    limit: int = Query(100, ge=1, le=1000),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """List metrics with pagination"""
    query = db.query(Metric).join(Run)
    
    # Filter by user_id only if auth is enabled
    user_id = get_user_id_for_query(current_user)
    if user_id:
        query = query.filter(Run.user_id == user_id)
    
    if run_id:
        query = query.filter(Metric.run_id == run_id)
    if metric_name:
        query = query.filter(Metric.metric_name == metric_name)
    
    total = query.count()
    metrics = query.order_by(Metric.timestamp.desc()).offset((page - 1) * limit).limit(limit).all()
    
    return MetricListResponse(
        metrics=metrics,
        total=total,
        page=page,
        limit=limit
    )

@router.get("/metrics/{metric_id}", response_model=MetricResponse)
async def get_metric(
    metric_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get metric details"""
    query = db.query(Metric).join(Run).filter(Metric.id == metric_id)
    
    # Filter by user_id only if auth is enabled
    user_id = get_user_id_for_query(current_user)
    if user_id:
        query = query.filter(Run.user_id == user_id)
    
    metric = query.first()
    
    if not metric:
        raise HTTPException(status_code=404, detail="Metric not found")
    
    return metric

