from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from uuid import UUID

from app.database import get_db
from app.schemas.project import ProjectCreate, ProjectUpdate, ProjectResponse
from app.models.project import Project
from app.api.deps import get_current_user, get_user_id_for_query
from app.models.user import User

router = APIRouter()

@router.post("/projects", response_model=ProjectResponse, status_code=201)
async def create_project(
    project: ProjectCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Create a new project"""
    # current_user will always be set (either real user or default user when auth disabled)
    db_project = Project(
        **project.model_dump(),
        user_id=current_user.id
    )
    db.add(db_project)
    db.commit()
    db.refresh(db_project)
    return db_project

@router.get("/projects", response_model=List[ProjectResponse])
async def list_projects(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """List all projects for the current user"""
    query = db.query(Project)
    
    # Filter by user_id only if auth is enabled
    user_id = get_user_id_for_query(current_user)
    if user_id:
        query = query.filter(Project.user_id == user_id)
    
    projects = query.all()
    return projects

@router.get("/projects/{project_id}", response_model=ProjectResponse)
async def get_project(
    project_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get project details"""
    query = db.query(Project).filter(Project.id == project_id)
    
    # Filter by user_id only if auth is enabled
    user_id = get_user_id_for_query(current_user)
    if user_id:
        query = query.filter(Project.user_id == user_id)
    
    project = query.first()
    
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    return project

@router.patch("/projects/{project_id}", response_model=ProjectResponse)
async def update_project(
    project_id: UUID,
    project_update: ProjectUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Update project"""
    query = db.query(Project).filter(Project.id == project_id)
    
    # Filter by user_id only if auth is enabled
    user_id = get_user_id_for_query(current_user)
    if user_id:
        query = query.filter(Project.user_id == user_id)
    
    project = query.first()
    
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    for field, value in project_update.model_dump(exclude_unset=True).items():
        setattr(project, field, value)
    
    db.commit()
    db.refresh(project)
    return project

@router.delete("/projects/{project_id}", status_code=204)
async def delete_project(
    project_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Delete project"""
    query = db.query(Project).filter(Project.id == project_id)
    
    # Filter by user_id only if auth is enabled
    user_id = get_user_id_for_query(current_user)
    if user_id:
        query = query.filter(Project.user_id == user_id)
    
    project = query.first()
    
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    db.delete(project)
    db.commit()
    return None

