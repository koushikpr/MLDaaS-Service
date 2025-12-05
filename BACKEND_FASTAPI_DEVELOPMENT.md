# Backend FastAPI Development Guide - MLDaaS

## Overview
Complete guide for developing the FastAPI backend service for MLDaaS, including project structure, database setup, API implementation, and deployment.

---

## 1. Project Structure

### Recommended Structure
```
backend/
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
├── .env
├── alembic.ini
├── main.py
├── app/
│   ├── __init__.py
│   ├── main.py              # FastAPI app initialization
│   ├── config.py            # Configuration management
│   ├── database.py          # Database connection
│   ├── models/              # SQLAlchemy models
│   │   ├── __init__.py
│   │   ├── user.py
│   │   ├── project.py
│   │   ├── run.py
│   │   ├── metric.py
│   │   └── model.py
│   ├── schemas/             # Pydantic schemas
│   │   ├── __init__.py
│   │   ├── user.py
│   │   ├── project.py
│   │   ├── run.py
│   │   └── metric.py
│   ├── api/                 # API routes
│   │   ├── __init__.py
│   │   ├── deps.py          # Dependencies (auth, db)
│   │   └── v1/
│   │       ├── __init__.py
│   │       ├── endpoints/
│   │       │   ├── __init__.py
│   │       │   ├── projects.py
│   │       │   ├── runs.py
│   │       │   ├── metrics.py
│   │       │   ├── models.py
│   │       │   ├── comparisons.py
│   │       │   ├── optimization.py
│   │       │   ├── predictions.py
│   │       │   ├── reproducibility.py
│   │       │   ├── cost.py
│   │       │   ├── auth.py
│   │       │   └── sync.py
│   │       └── api.py        # API router
│   ├── services/            # Business logic
│   │   ├── __init__.py
│   │   ├── comparison.py
│   │   ├── optimization.py
│   │   ├── prediction.py
│   │   └── sync.py
│   ├── websocket/           # WebSocket handlers
│   │   ├── __init__.py
│   │   └── manager.py
│   └── utils/               # Utilities
│       ├── __init__.py
│       ├── security.py
│       └── helpers.py
├── migrations/              # Alembic migrations
│   └── versions/
├── tests/                   # Tests
│   ├── __init__.py
│   ├── test_api/
│   ├── test_services/
│   └── conftest.py
└── scripts/                 # Utility scripts
    └── init_db.py
```

---

## 2. FastAPI Application Setup

### main.py
```python
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.v1.api import api_router
from app.config import settings

app = FastAPI(
    title="MLDaaS API",
    description="Machine Learning Data as a Service API",
    version="0.1.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API router
app.include_router(api_router, prefix="/api/v1")

@app.get("/health")
async def health_check():
    return {"status": "healthy"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
```

---

## 3. Configuration Management

### app/config.py
```python
from pydantic_settings import BaseSettings
from typing import List

class Settings(BaseSettings):
    # Database
    DATABASE_URL: str
    POSTGRES_USER: str = "mldaas"
    POSTGRES_PASSWORD: str
    POSTGRES_DB: str = "mldaas"
    
    # API
    SECRET_KEY: str
    API_KEY: str
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    # CORS
    CORS_ORIGINS: List[str] = ["http://localhost:3000"]
    
    # Redis
    REDIS_URL: str = "redis://localhost:6379"
    
    # Storage
    S3_BUCKET_NAME: str
    AWS_ACCESS_KEY_ID: str
    AWS_SECRET_ACCESS_KEY: str
    S3_REGION: str = "us-east-1"
    
    # Sync
    SYNC_BATCH_SIZE: int = 10
    SYNC_BATCH_INTERVAL: int = 30
    
    class Config:
        env_file = ".env"
        case_sensitive = True

settings = Settings()
```

---

## 4. Database Setup

### Database Connection (app/database.py)
```python
from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from app.config import settings

engine = create_engine(
    settings.DATABASE_URL,
    pool_pre_ping=True,
    pool_size=10,
    max_overflow=20
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

def get_db():
    """Dependency for getting database session"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
```

### Database Models

#### app/models/user.py
```python
from sqlalchemy import Column, String, Boolean, DateTime
from sqlalchemy.dialects.postgresql import UUID
import uuid
from app.database import Base
from datetime import datetime

class User(Base):
    __tablename__ = "users"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    email = Column(String(255), unique=True, nullable=False, index=True)
    username = Column(String(255), unique=True, nullable=False)
    password_hash = Column(String(255))
    api_key = Column(String(255), unique=True, index=True)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
```

#### app/models/run.py
```python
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
    
    __table_args__ = (
        {"postgresql_partition_by": "RANGE (created_at)"},  # Optional: partitioning
    )
```

#### app/models/metric.py
```python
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
    metadata = Column(JSONB)
    
    run = relationship("Run", back_populates="metrics")
    
    __table_args__ = (
        {"postgresql_partition_by": "RANGE (timestamp)"},  # Optional: time-series partitioning
    )
```

---

## 5. Pydantic Schemas

### app/schemas/run.py
```python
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
```

---

## 6. API Endpoints Implementation

### app/api/v1/endpoints/runs.py
```python
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from uuid import UUID

from app.database import get_db
from app.schemas.run import RunCreate, RunUpdate, RunResponse, RunListResponse
from app.models.run import Run
from app.api.deps import get_current_user

router = APIRouter()

@router.post("/runs", response_model=RunResponse, status_code=201)
async def create_run(
    run: RunCreate,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """Create a new run"""
    # Check if run already exists
    existing = db.query(Run).filter(
        Run.project_id == run.project_id,
        Run.run_id == run.run_id
    ).first()
    
    if existing:
        raise HTTPException(status_code=409, detail="Run already exists")
    
    db_run = Run(
        **run.dict(),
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
    current_user = Depends(get_current_user)
):
    """List runs with pagination"""
    query = db.query(Run).filter(Run.user_id == current_user.id)
    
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
    current_user = Depends(get_current_user)
):
    """Get run details"""
    run = db.query(Run).filter(
        Run.id == run_id,
        Run.user_id == current_user.id
    ).first()
    
    if not run:
        raise HTTPException(status_code=404, detail="Run not found")
    
    return run

@router.patch("/runs/{run_id}", response_model=RunResponse)
async def update_run(
    run_id: UUID,
    run_update: RunUpdate,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """Update run"""
    run = db.query(Run).filter(
        Run.id == run_id,
        Run.user_id == current_user.id
    ).first()
    
    if not run:
        raise HTTPException(status_code=404, detail="Run not found")
    
    for field, value in run_update.dict(exclude_unset=True).items():
        setattr(run, field, value)
    
    db.commit()
    db.refresh(run)
    return run
```

---

## 7. Authentication & Authorization

### app/api/deps.py
```python
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.user import User
from app.config import settings
import jwt

security = HTTPBearer()

def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
) -> User:
    """Get current authenticated user"""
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
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication credentials"
        )
```

---

## 8. WebSocket Implementation

### app/websocket/manager.py
```python
from fastapi import WebSocket
from typing import List, Dict
import json

class ConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []
        self.run_subscriptions: Dict[str, List[WebSocket]] = {}
    
    async def connect(self, websocket: WebSocket, run_id: str = None):
        await websocket.accept()
        self.active_connections.append(websocket)
        
        if run_id:
            if run_id not in self.run_subscriptions:
                self.run_subscriptions[run_id] = []
            self.run_subscriptions[run_id].append(websocket)
    
    def disconnect(self, websocket: WebSocket, run_id: str = None):
        self.active_connections.remove(websocket)
        if run_id and run_id in self.run_subscriptions:
            self.run_subscriptions[run_id].remove(websocket)
    
    async def broadcast(self, message: dict):
        """Broadcast to all connected clients"""
        for connection in self.active_connections:
            try:
                await connection.send_json(message)
            except:
                self.active_connections.remove(connection)
    
    async def send_to_run(self, run_id: str, message: dict):
        """Send message to clients subscribed to specific run"""
        if run_id in self.run_subscriptions:
            for connection in self.run_subscriptions[run_id]:
                try:
                    await connection.send_json(message)
                except:
                    self.run_subscriptions[run_id].remove(connection)

manager = ConnectionManager()
```

### WebSocket Endpoint
```python
from fastapi import WebSocket, Depends
from app.websocket.manager import manager
from app.api.deps import get_current_user_ws

@app.websocket("/ws")
async def websocket_endpoint(
    websocket: WebSocket,
    run_id: str = None
):
    await manager.connect(websocket, run_id)
    try:
        while True:
            data = await websocket.receive_text()
            # Handle client messages
            message = json.loads(data)
            if message.get("type") == "subscribe":
                await manager.connect(websocket, message.get("run_id"))
    except:
        manager.disconnect(websocket, run_id)
```

---

## 9. Database Migrations (Alembic)

### Setup
```bash
# Install Alembic
pip install alembic

# Initialize
alembic init migrations

# Configure alembic.ini
sqlalchemy.url = postgresql://mldaas:mldaas@localhost/mldaas
```

### Creating Migrations
```bash
# Create migration
alembic revision --autogenerate -m "Create initial tables"

# Apply migration
alembic upgrade head

# Rollback
alembic downgrade -1
```

### Migration Example
```python
"""Create initial tables

Revision ID: 001_initial
"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

def upgrade():
    op.create_table(
        'users',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('email', sa.String(255), nullable=False, unique=True),
        sa.Column('api_key', sa.String(255), unique=True),
        # ... more columns
    )
    
    op.create_table(
        'projects',
        # ... table definition
    )

def downgrade():
    op.drop_table('projects')
    op.drop_table('users')
```

---

## 10. Background Tasks

### Using FastAPI BackgroundTasks
```python
from fastapi import BackgroundTasks
from app.services.sync import sync_metrics_to_storage

@router.post("/runs/{run_id}/metrics")
async def sync_metrics(
    run_id: UUID,
    metrics: List[dict],
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    """Sync metrics and process in background"""
    # Save to database
    # ...
    
    # Process in background
    background_tasks.add_task(sync_metrics_to_storage, run_id, metrics)
    
    return {"success": True}
```

### Using Celery (For Heavy Tasks)
```python
# celery_app.py
from celery import Celery
from app.config import settings

celery_app = Celery(
    "mldaas",
    broker=settings.REDIS_URL,
    backend=settings.REDIS_URL
)

@celery_app.task
def process_optimization(project_id: str, config: dict):
    # Heavy optimization task
    pass
```

---

## 11. Testing

### Test Setup (tests/conftest.py)
```python
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.main import app
from app.database import Base, get_db

SQLALCHEMY_DATABASE_URL = "postgresql://test:test@localhost/test_mldaas"

engine = create_engine(SQLALCHEMY_DATABASE_URL)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

@pytest.fixture
def db():
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()
        Base.metadata.drop_all(bind=engine)

@pytest.fixture
def client(db):
    def override_get_db():
        try:
            yield db
        finally:
            db.close()
    app.dependency_overrides[get_db] = override_get_db
    yield TestClient(app)
    app.dependency_overrides.clear()
```

### Example Test
```python
def test_create_run(client):
    response = client.post(
        "/api/v1/runs",
        json={
            "run_id": "test-123",
            "project_id": "proj-123",
            "name": "test-run"
        },
        headers={"Authorization": "Bearer test-api-key"}
    )
    assert response.status_code == 201
    assert response.json()["run_id"] == "test-123"
```

---

## 12. Docker Compose Setup

### docker-compose.yml
```yaml
version: '3.8'

services:
  api:
    build: .
    ports:
      - "8000:8000"
    environment:
      - DATABASE_URL=postgresql://mldaas:mldaas@db:5432/mldaas
      - REDIS_URL=redis://redis:6379
    depends_on:
      - db
      - redis
    volumes:
      - ./:/app
    command: uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload

  db:
    image: postgres:15-alpine
    environment:
      - POSTGRES_USER=mldaas
      - POSTGRES_PASSWORD=mldaas
      - POSTGRES_DB=mldaas
    ports:
      - "5432:5432"
    volumes:
      - postgres_data:/var/lib/postgresql/data

  redis:
    image: redis:7-alpine
    ports:
      - "6379:6379"

volumes:
  postgres_data:
```

### Running
```bash
# Start services
docker-compose up -d

# Run migrations
docker-compose exec api alembic upgrade head

# View logs
docker-compose logs -f api
```

---

## 13. Environment Configuration

### .env File
```bash
# Database
DATABASE_URL=postgresql://mldaas:mldaas@localhost:5432/mldaas
POSTGRES_USER=mldaas
POSTGRES_PASSWORD=mldaas
POSTGRES_DB=mldaas

# API
SECRET_KEY=your-secret-key-here
API_KEY=your-api-key-here

# CORS
CORS_ORIGINS=["http://localhost:3000","https://app.mldaas.com"]

# Redis
REDIS_URL=redis://localhost:6379

# Storage
S3_BUCKET_NAME=mldaas-storage
AWS_ACCESS_KEY_ID=your-key
AWS_SECRET_ACCESS_KEY=your-secret
S3_REGION=us-east-1
```

---

## 14. API Documentation

### OpenAPI/Swagger
- Automatically generated by FastAPI
- Available at `/docs` (Swagger UI)
- Available at `/redoc` (ReDoc)

### Custom Documentation
```python
@app.get(
    "/api/v1/runs",
    response_model=RunListResponse,
    summary="List all runs",
    description="Get a paginated list of runs with optional filtering",
    responses={
        200: {"description": "Successful response"},
        401: {"description": "Unauthorized"},
    }
)
```

---

## 15. Error Handling

### Custom Exception Handlers
```python
from fastapi import Request, status
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError

@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={
            "success": False,
            "error": {
                "code": "VALIDATION_ERROR",
                "message": "Validation error",
                "details": exc.errors()
            }
        }
    )

@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "success": False,
            "error": {
                "code": exc.detail.get("code", "HTTP_ERROR"),
                "message": exc.detail.get("message", str(exc.detail))
            }
        }
    )
```

---

## 16. Performance Optimization

### Database Optimization
- Indexes on frequently queried columns
- Connection pooling
- Query optimization
- Read replicas for read-heavy workloads

### Caching Strategy
```python
from functools import lru_cache
from redis import Redis
from app.config import settings

redis_client = Redis.from_url(settings.REDIS_URL)

def get_cached_runs(project_id: str):
    cache_key = f"runs:project:{project_id}"
    cached = redis_client.get(cache_key)
    if cached:
        return json.loads(cached)
    # Fetch from database
    runs = fetch_runs_from_db(project_id)
    redis_client.setex(cache_key, 300, json.dumps(runs))  # 5 min TTL
    return runs
```

---

## 17. Deployment

### Production Dockerfile
```dockerfile
FROM python:3.11-slim

WORKDIR /app

# Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application
COPY . .

# Run migrations and start server
CMD ["sh", "-c", "alembic upgrade head && uvicorn app.main:app --host 0.0.0.0 --port 8000"]
```

### Production Deployment Steps
1. Build Docker image
2. Push to container registry
3. Deploy to ECS/Kubernetes
4. Run database migrations
5. Configure environment variables
6. Set up monitoring

---

## 18. Monitoring

### Health Checks
```python
@app.get("/health")
async def health_check(db: Session = Depends(get_db)):
    try:
        # Check database
        db.execute("SELECT 1")
        db_status = "healthy"
    except:
        db_status = "unhealthy"
    
    return {
        "status": "healthy" if db_status == "healthy" else "degraded",
        "database": db_status,
        "timestamp": datetime.utcnow().isoformat()
    }
```

### Logging
```python
import logging
from app.config import settings

logging.basicConfig(
    level=settings.LOG_LEVEL,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)

logger = logging.getLogger(__name__)
```

---

## 19. Security Best Practices

### Input Validation
- Use Pydantic schemas for all inputs
- Validate all user inputs
- Sanitize file paths
- Prevent SQL injection (use ORM)

### Rate Limiting
```python
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address

limiter = Limiter(key_func=get_remote_address)
app.state.limiter = limiter

@router.post("/runs")
@limiter.limit("10/minute")
async def create_run(request: Request, ...):
    pass
```

### Security Headers
```python
from fastapi.middleware.trustedhost import TrustedHostMiddleware

app.add_middleware(
    TrustedHostMiddleware,
    allowed_hosts=["api.mldaas.com"]
)
```

---

## 20. Testing Strategy

### Unit Tests
- Test individual functions
- Mock external dependencies
- Test error handling

### Integration Tests
- Test API endpoints
- Test database operations
- Test authentication

### E2E Tests
- Test complete workflows
- Test with real database
- Test WebSocket connections

---

## 21. Development Workflow

### Local Development
```bash
# Start services
docker-compose up -d

# Run migrations
alembic upgrade head

# Run tests
pytest

# Start development server
uvicorn app.main:app --reload
```

### Code Quality
- Use Black for formatting
- Use flake8 for linting
- Use mypy for type checking
- Pre-commit hooks

---

## 22. Next Steps

1. Implement all API endpoints
2. Set up WebSocket for real-time updates
3. Implement background sync service
4. Add comprehensive tests
5. Set up CI/CD pipeline
6. Deploy to production

