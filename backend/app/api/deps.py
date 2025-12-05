from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from typing import Optional
from app.database import get_db
from app.models.user import User
from app.config import settings
from app.utils.security import get_password_hash, generate_api_key
import uuid
from datetime import datetime

security = HTTPBearer(auto_error=False)

def get_or_create_default_user(db: Session) -> User:
    """Get or create a default user for testing when auth is disabled"""
    DEFAULT_USER_ID = uuid.UUID('00000000-0000-0000-0000-000000000000')
    
    user = db.query(User).filter(User.id == DEFAULT_USER_ID).first()
    if not user:
        # Use a valid pre-computed bcrypt hash to avoid bcrypt initialization issues
        # This is a valid bcrypt hash of "test" that won't trigger passlib's bug detection
        # Format: $2b$12$<22 chars salt><31 chars hash>
        # Since password verification is not used when DISABLE_AUTH=True, any valid format works
        password_hash = "$2b$12$EixZaYVK1fsbw1ZfbX3OXePaWxn96p36WQoeG6Lruj3vjPGga31lW"
        
        user = User(
            id=DEFAULT_USER_ID,
            email="test@mldaas.local",
            username="test_user",
            password_hash=password_hash,
            api_key=generate_api_key(),
            is_active=True,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow()
        )
        db.add(user)
        db.commit()
        db.refresh(user)
    return user

def get_current_user(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(security),
    db: Session = Depends(get_db)
) -> User:
    """Get current authenticated user (optional if auth is disabled)"""
    # If auth is disabled, return default user
    if settings.DISABLE_AUTH:
        return get_or_create_default_user(db)
    
    # If no credentials provided, raise error
    if not credentials:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required"
        )
    
    token = credentials.credentials
    
    try:
        # Verify API key
        user = db.query(User).filter(User.api_key == token).first()
        if not user or not user.is_active:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid authentication credentials"
            )
        return user
    except HTTPException:
        raise
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication credentials"
        )

def get_user_id_for_query(current_user: User) -> Optional[uuid.UUID]:
    """Get user_id for queries, returns None if auth is disabled (to allow all records)"""
    # When auth is disabled, don't filter by user_id (show all records)
    if settings.DISABLE_AUTH:
        return None
    return current_user.id
