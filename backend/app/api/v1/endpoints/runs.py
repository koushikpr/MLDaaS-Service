from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from uuid import UUID

from app.database import get_db
from app.schemas.run import RunCreate, RunUpdate, RunResponse, RunListResponse
from app.models.run import Run
from app.api.deps import get_current_user, get_user_id_for_query
from app.models.user import User

router = APIRouter()

@router.post("/runs", response_model=RunResponse, status_code=201)
async def create_run(
    run: RunCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Create a new run"""
    # Check if run already exists
    existing = db.query(Run).filter(
        Run.project_id == run.project_id,
        Run.run_id == run.run_id
    ).first()
    
    if existing:
        raise HTTPException(status_code=409, detail="Run already exists")
    
    # current_user will always be set (either real user or default user when auth disabled)
    db_run = Run(
        **run.model_dump(),
        user_id=current_user.id
    )
    db.add(db_run)
    db.commit()
    db.refresh(db_run)
    return db_run

@router.get("/runs", response_model=RunListResponse)
async def list_runs(
    project_id: Optional[UUID] = Query(None),
    status: Optional[str] = Query(None),
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """List runs with pagination"""
    query = db.query(Run)
    
    # Filter by user_id only if auth is enabled
    user_id = get_user_id_for_query(current_user)
    if user_id:
        query = query.filter(Run.user_id == user_id)
    
    if project_id:
        query = query.filter(Run.project_id == project_id)
    if status:
        query = query.filter(Run.status == status)
    
    total = query.count()
    runs = query.offset((page - 1) * limit).limit(limit).all()
    
    return RunListResponse(
        runs=runs,
        total=total,
        page=page,
        limit=limit
    )

@router.get("/runs/{run_id}", response_model=RunResponse)
async def get_run(
    run_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get run details"""
    query = db.query(Run).filter(Run.id == run_id)
    
    # Filter by user_id only if auth is enabled
    user_id = get_user_id_for_query(current_user)
    if user_id:
        query = query.filter(Run.user_id == user_id)
    
    run = query.first()
    
    if not run:
        raise HTTPException(status_code=404, detail="Run not found")
    
    return run

@router.patch("/runs/{run_id}", response_model=RunResponse)
async def update_run(
    run_id: UUID,
    run_update: RunUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Update run"""
    query = db.query(Run).filter(Run.id == run_id)
    
    # Filter by user_id only if auth is enabled
    user_id = get_user_id_for_query(current_user)
    if user_id:
        query = query.filter(Run.user_id == user_id)
    
    run = query.first()
    
    if not run:
        raise HTTPException(status_code=404, detail="Run not found")
    
    for field, value in run_update.model_dump(exclude_unset=True).items():
        setattr(run, field, value)
    
    db.commit()
    db.refresh(run)
    return run

@router.delete("/runs/{run_id}", status_code=204)
async def delete_run(
    run_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Delete run"""
    query = db.query(Run).filter(Run.id == run_id)
    
    # Filter by user_id only if auth is enabled
    user_id = get_user_id_for_query(current_user)
    if user_id:
        query = query.filter(Run.user_id == user_id)
    
    run = query.first()
    
    if not run:
        raise HTTPException(status_code=404, detail="Run not found")
    
    db.delete(run)
    db.commit()
    return None

