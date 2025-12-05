# Architecture & Deployment Guide - MLDaaS

## Overview
This document describes the complete system architecture, deployment strategies, and infrastructure setup for MLDaaS in production environments.

---

## 1. System Architecture

### High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                    USER'S MACHINE (Local)                        │
│                                                                  │
│  ┌──────────────┐         ┌──────────────┐                     │
│  │ Python Code  │────────▶│ MLDaaS Lib   │                     │
│  │ (Training)   │         │ (Local)      │                     │
│  └──────────────┘         └──────┬───────┘                     │
│                                  │                              │
│                                  │ Writes locally               │
│                                  ▼                              │
│                          ┌──────────────┐                      │
│                          │ Local Files  │                      │
│                          │ ~/.mldaas/   │                      │
│                          └──────┬───────┘                      │
│                                  │                              │
│                                  │ Background Sync (optional)   │
│                                  │ HTTPS                       │
└──────────────────────────────────┼──────────────────────────────┘
                                   │
                                   ▼
┌─────────────────────────────────────────────────────────────────┐
│                    CLOUD INFRASTRUCTURE                         │
│                                                                  │
│  ┌──────────────┐         ┌──────────────┐                     │
│  │   Nginx      │────────▶│   FastAPI     │                     │
│  │  (Reverse    │         │   (API)      │                     │
│  │   Proxy)     │         └──────┬───────┘                     │
│  └──────────────┘                │                              │
│                                   │                              │
│                                   │ Database                    │
│                                   ▼                              │
│                          ┌──────────────┐                      │
│                          │ PostgreSQL   │                      │
│                          │  Database    │                      │
│                          └──────┬───────┘                      │
│                                   │                              │
│                                   │ Large Files                 │
│                                   ▼                              │
│                          ┌──────────────┐                      │
│                          │   S3/GCS     │                      │
│                          │  (Storage)   │                      │
│                          └──────────────┘                      │
│                                                                  │
│  ┌──────────────┐                                               │
│  │  WebSocket   │ (Real-time updates)                           │
│  │   Server     │                                               │
│  └──────────────┘                                               │
└─────────────────────────────────────────────────────────────────┘
         │
         │ REST API / WebSocket
         ▼
┌─────────────────────────────────────────────────────────────────┐
│                    FRONTEND (Vercel/EC2)                        │
│                                                                  │
│  ┌──────────────┐                                               │
│  │ React App    │                                               │
│  │ (Dashboard)  │                                               │
│  └──────────────┘                                               │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
```

---

## 2. Deployment Architecture

### Docker Compose Setup (Development/Testing)

#### docker-compose.yml
```yaml
version: '3.8'

services:
  # FastAPI Backend
  api:
    build:
      context: ./backend
      dockerfile: Dockerfile
    ports:
      - "8000:8000"
    environment:
      - DATABASE_URL=postgresql://mldaas:mldaas@db:5432/mldaas
      - REDIS_URL=redis://redis:6379
      - SECRET_KEY=${SECRET_KEY}
      - API_KEY=${API_KEY}
    volumes:
      - ./backend:/app
    depends_on:
      - db
      - redis
    command: uvicorn main:app --host 0.0.0.0 --port 8000 --reload

  # PostgreSQL Database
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
      - ./backend/migrations:/docker-entrypoint-initdb.d

  # Redis (for caching and queues)
  redis:
    image: redis:7-alpine
    ports:
      - "6379:6379"
    volumes:
      - redis_data:/data

  # Nginx (Reverse Proxy)
  nginx:
    image: nginx:alpine
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - ./nginx/nginx.conf:/etc/nginx/nginx.conf
      - ./nginx/ssl:/etc/nginx/ssl
    depends_on:
      - api

volumes:
  postgres_data:
  redis_data:
```

#### Backend Dockerfile
```dockerfile
FROM python:3.11-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    postgresql-client \
    && rm -rf /var/lib/apt/lists/*

# Install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Expose port
EXPOSE 8000

# Run application
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
```

---

### Production Deployment (AWS/GCP/Azure)

#### Option 1: AWS ECS with Fargate

**Architecture**:
```
Internet
   │
   ▼
┌──────────┐
│  ALB     │ (Application Load Balancer)
└────┬─────┘
     │
     ▼
┌──────────┐
│  ECS     │ (Fargate Tasks)
│  Tasks   │
└────┬─────┘
     │
     ▼
┌──────────┐
│   RDS    │ (PostgreSQL)
└──────────┘
```

**Configuration**:
- ECS Fargate tasks (auto-scaling)
- RDS PostgreSQL (Multi-AZ)
- S3 for large files
- CloudFront CDN
- Route 53 DNS

---

#### Option 2: Kubernetes (GCP/AWS/Azure)

**Architecture**:
```
Internet
   │
   ▼
┌──────────┐
│ Ingress  │ (Nginx/ALB)
└────┬─────┘
     │
     ▼
┌──────────┐
│   K8s    │ (Pods, Services)
│ Cluster  │
└────┬─────┘
     │
     ▼
┌──────────┐
│ Database │ (Managed PostgreSQL)
└──────────┘
```

---

## 3. Database Schema Design

### PostgreSQL Schema

#### Projects Table
```sql
CREATE TABLE projects (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name VARCHAR(255) NOT NULL UNIQUE,
    description TEXT,
    user_id UUID NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    tags TEXT[],
    metadata JSONB,
    
    CONSTRAINT fk_user FOREIGN KEY (user_id) REFERENCES users(id)
);

CREATE INDEX idx_projects_user ON projects(user_id);
CREATE INDEX idx_projects_name ON projects(name);
```

#### Runs Table
```sql
CREATE TABLE runs (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    run_id VARCHAR(255) NOT NULL,
    project_id UUID NOT NULL,
    name VARCHAR(255),
    status VARCHAR(50) DEFAULT 'running',
    library VARCHAR(50),
    user_id UUID NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    completed_at TIMESTAMP,
    duration INTERVAL,
    hyperparameters JSONB,
    config JSONB,
    system_info JSONB,
    tags TEXT[],
    
    CONSTRAINT fk_project FOREIGN KEY (project_id) REFERENCES projects(id),
    CONSTRAINT fk_user FOREIGN KEY (user_id) REFERENCES users(id),
    UNIQUE(project_id, run_id)
);

CREATE INDEX idx_runs_project ON runs(project_id);
CREATE INDEX idx_runs_user ON runs(user_id);
CREATE INDEX idx_runs_status ON runs(status);
CREATE INDEX idx_runs_created ON runs(created_at);
```

#### Metrics Table (Time Series)
```sql
CREATE TABLE metrics (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    run_id UUID NOT NULL,
    step INTEGER NOT NULL,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    metric_name VARCHAR(255) NOT NULL,
    metric_value DOUBLE PRECISION,
    metric_type VARCHAR(50), -- 'scalar', 'histogram', 'image', etc.
    metadata JSONB,
    
    CONSTRAINT fk_run FOREIGN KEY (run_id) REFERENCES runs(id) ON DELETE CASCADE
);

CREATE INDEX idx_metrics_run_step ON metrics(run_id, step);
CREATE INDEX idx_metrics_run_name ON metrics(run_id, metric_name);
CREATE INDEX idx_metrics_timestamp ON metrics(timestamp);
```

#### Models Table
```sql
CREATE TABLE models (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    model_id VARCHAR(255) NOT NULL UNIQUE,
    run_id UUID,
    name VARCHAR(255) NOT NULL,
    library VARCHAR(50),
    version VARCHAR(50),
    parent_version VARCHAR(50),
    user_id UUID NOT NULL,
    input_spec JSONB,
    output_spec JSONB,
    wrapper_description JSONB,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    tags TEXT[],
    
    CONSTRAINT fk_run FOREIGN KEY (run_id) REFERENCES runs(id),
    CONSTRAINT fk_user FOREIGN KEY (user_id) REFERENCES users(id)
);

CREATE INDEX idx_models_run ON models(run_id);
CREATE INDEX idx_models_user ON models(user_id);
CREATE INDEX idx_models_version ON models(version);
```

#### Users Table
```sql
CREATE TABLE users (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    email VARCHAR(255) NOT NULL UNIQUE,
    username VARCHAR(255) NOT NULL UNIQUE,
    password_hash VARCHAR(255),
    api_key VARCHAR(255) UNIQUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    is_active BOOLEAN DEFAULT true
);

CREATE INDEX idx_users_email ON users(email);
CREATE INDEX idx_users_api_key ON users(api_key);
```

#### Sync Queue Table
```sql
CREATE TABLE sync_queue (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL,
    run_id UUID,
    sync_type VARCHAR(50), -- 'run', 'metric', 'model'
    data JSONB NOT NULL,
    status VARCHAR(50) DEFAULT 'pending', -- 'pending', 'processing', 'completed', 'failed'
    retry_count INTEGER DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    processed_at TIMESTAMP,
    
    CONSTRAINT fk_user FOREIGN KEY (user_id) REFERENCES users(id)
);

CREATE INDEX idx_sync_queue_status ON sync_queue(status);
CREATE INDEX idx_sync_queue_user ON sync_queue(user_id);
```

---

## 4. File Storage Strategy

### Local Storage (User's Machine)
- **Location**: `~/.mldaas/runs/`
- **Format**: JSON/JSONL files
- **Structure**: Organized by project/run_id

### Cloud Storage (S3/GCS/Azure Blob)

#### Small Files (< 1MB)
- Stored directly in PostgreSQL (JSONB)
- Fast access, no external dependency

#### Large Files (> 1MB)
- Stored in object storage (S3/GCS)
- Database stores reference/URL
- Examples: Model artifacts, large metric files, exports

#### Storage Structure
```
s3://mldaas-bucket/
├── users/
│   └── {user_id}/
│       ├── runs/
│       │   └── {run_id}/
│       │       ├── metrics.jsonl
│       │       └── artifacts/
│       └── models/
│           └── {model_id}/
│               └── weights/
```

---

## 5. Communication Patterns

### REST API (Primary)

#### Request Flow
```
Client → Nginx → FastAPI → Database → Response
```

#### Endpoints
- `GET /api/v1/runs` - List runs
- `POST /api/v1/runs` - Create run
- `GET /api/v1/runs/{id}` - Get run details
- `POST /api/v1/runs/{id}/metrics` - Sync metrics
- `PATCH /api/v1/runs/{id}` - Update run

---

### WebSocket (Real-Time)

#### Connection Flow
```
Client → WebSocket Handshake → FastAPI WebSocket Endpoint
Client ← Real-time Updates ← FastAPI Broadcast
```

#### Implementation
```python
# FastAPI WebSocket
from fastapi import WebSocket
from typing import List

class ConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []
    
    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)
    
    async def broadcast(self, message: dict):
        for connection in self.active_connections:
            await connection.send_json(message)

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await manager.connect(websocket)
    try:
        while True:
            data = await websocket.receive_text()
            # Handle client messages
    except:
        manager.disconnect(websocket)
```

---

### Background Sync (Library → API)

#### Implementation
```python
# Python Library (Background Thread)
class SyncService:
    def queue_sync(self, run_id, data):
        self.sync_queue.put({
            'run_id': run_id,
            'data': data,
            'timestamp': time.time()
        })
    
    def _sync_worker(self):
        while True:
            item = self.sync_queue.get()
            try:
                requests.post(f"{api_url}/api/v1/sync", json=item)
            except:
                # Retry later
                self.sync_queue.put(item)
```

---

## 6. Security Architecture

### Authentication Flow

```
1. User provides API key
   ↓
2. Backend validates API key
   ↓
3. Generate JWT token (optional)
   ↓
4. Use token for subsequent requests
```

### Authorization
- User can only access their own data
- Project-level permissions (future)
- Team/organization support (future)

### Data Encryption
- **In Transit**: HTTPS/TLS 1.3
- **At Rest**: Database encryption, S3 encryption
- **API Keys**: Encrypted storage (future)

---

## 7. Scalability Considerations

### Horizontal Scaling

#### API Servers
- Stateless FastAPI instances
- Load balancer distributes traffic
- Auto-scaling based on CPU/memory

#### Database
- Read replicas for read-heavy operations
- Connection pooling
- Query optimization

#### Caching
- Redis for frequently accessed data
- Cache run lists, project metadata
- TTL-based invalidation

### Vertical Scaling
- Database: Larger instances for more data
- API: More CPU/memory for processing
- Storage: Increase S3 capacity

---

## 8. Monitoring and Observability

### Metrics to Monitor

#### Application Metrics
- Request rate (requests/second)
- Response time (p50, p95, p99)
- Error rate
- Active connections

#### Database Metrics
- Query performance
- Connection pool usage
- Replication lag

#### Infrastructure Metrics
- CPU usage
- Memory usage
- Disk I/O
- Network throughput

### Logging

#### Log Levels
- **ERROR**: Failures, exceptions
- **WARN**: Retries, degraded performance
- **INFO**: Important events, sync operations
- **DEBUG**: Detailed debugging info

#### Log Aggregation
- Centralized logging (ELK, CloudWatch, etc.)
- Structured logging (JSON format)
- Log retention policies

### Alerting
- High error rates
- Slow response times
- Database connection issues
- Disk space warnings
- API unavailability

---

## 9. Docker Compose Development Setup

### Directory Structure
```
backend/
├── Dockerfile
├── requirements.txt
├── main.py
├── app/
│   ├── __init__.py
│   ├── api/
│   │   └── v1/
│   │       └── endpoints/
│   ├── models/
│   ├── schemas/
│   └── db/
├── migrations/
└── tests/

docker-compose.yml
nginx/
└── nginx.conf
.env
```

### Environment Variables (.env)
```bash
# Database
DATABASE_URL=postgresql://mldaas:mldaas@db:5432/mldaas
POSTGRES_USER=mldaas
POSTGRES_PASSWORD=mldaas
POSTGRES_DB=mldaas

# API
SECRET_KEY=your-secret-key-here
API_KEY=your-api-key-here

# Redis
REDIS_URL=redis://redis:6379

# Storage (S3)
AWS_ACCESS_KEY_ID=your-key
AWS_SECRET_ACCESS_KEY=your-secret
S3_BUCKET_NAME=mldaas-storage
S3_REGION=us-east-1
```

### Running Development Environment
```bash
# Start all services
docker-compose up -d

# View logs
docker-compose logs -f api

# Run migrations
docker-compose exec api alembic upgrade head

# Stop services
docker-compose down
```

---

## 10. Production Deployment Steps

### Step 1: Infrastructure Setup
1. Provision cloud resources (ECS, RDS, S3)
2. Set up VPC and security groups
3. Configure load balancer
4. Set up DNS (Route 53)

### Step 2: Database Setup
1. Create RDS PostgreSQL instance
2. Run migrations
3. Set up read replicas
4. Configure backups

### Step 3: Application Deployment
1. Build Docker image
2. Push to container registry (ECR)
3. Deploy to ECS/Kubernetes
4. Configure environment variables

### Step 4: Monitoring Setup
1. Set up CloudWatch/Datadog
2. Configure alerts
3. Set up log aggregation
4. Create dashboards

### Step 5: Security Hardening
1. Enable SSL/TLS
2. Configure WAF
3. Set up API rate limiting
4. Enable database encryption

---

## 11. Performance Optimization

### Database Optimization
- Indexes on frequently queried columns
- Query optimization
- Connection pooling
- Read replicas for read-heavy workloads

### API Optimization
- Response caching (Redis)
- Pagination for large result sets
- Compression (gzip)
- CDN for static assets

### Storage Optimization
- Compression for large files
- Lifecycle policies (move old data to cold storage)
- Deduplication
- Efficient serialization

---

## 12. Disaster Recovery

### Backup Strategy
- **Database**: Daily automated backups
- **S3**: Versioning enabled
- **Configuration**: Infrastructure as code

### Recovery Procedures
- Database restore from backup
- S3 data recovery
- Service restoration
- Data validation

### RTO/RPO Targets
- **RTO**: 1 hour (Recovery Time Objective)
- **RPO**: 24 hours (Recovery Point Objective)

---

## 13. Cost Optimization

### Resource Right-Sizing
- Start with smaller instances
- Monitor and adjust
- Use auto-scaling
- Reserved instances for predictable workloads

### Storage Optimization
- Lifecycle policies (move to cheaper storage)
- Compression
- Deduplication
- Archive old data

### Compute Optimization
- Use spot instances for non-critical workloads
- Container optimization
- Efficient algorithms

---

## 14. Security Best Practices

### API Security
- Rate limiting
- Input validation
- SQL injection prevention
- XSS prevention
- CSRF protection

### Infrastructure Security
- VPC isolation
- Security groups
- WAF (Web Application Firewall)
- DDoS protection
- Regular security audits

### Data Security
- Encryption at rest
- Encryption in transit
- Access controls
- Audit logging
- Data retention policies

---

## 15. Testing Strategy

### Unit Tests
- API endpoint tests
- Database model tests
- Business logic tests

### Integration Tests
- End-to-end API flows
- Database integration
- External service integration

### Load Tests
- Stress testing
- Performance testing
- Scalability testing

### Security Tests
- Penetration testing
- Vulnerability scanning
- Security audits

---

## 16. Deployment Checklist

### Pre-Deployment
- [ ] All tests passing
- [ ] Security scan completed
- [ ] Performance testing done
- [ ] Documentation updated
- [ ] Backup strategy in place

### Deployment
- [ ] Database migrations run
- [ ] Environment variables configured
- [ ] SSL certificates installed
- [ ] Monitoring configured
- [ ] Alerts set up

### Post-Deployment
- [ ] Smoke tests passed
- [ ] Monitoring verified
- [ ] Performance metrics checked
- [ ] User acceptance testing
- [ ] Rollback plan ready

---

## 17. Maintenance Procedures

### Regular Maintenance
- Database vacuum/analyze
- Log rotation
- Backup verification
- Security updates
- Dependency updates

### Monitoring
- Daily: Check error rates, response times
- Weekly: Review performance metrics
- Monthly: Security audit, cost review

---

## 18. Troubleshooting Guide

### Common Issues

#### High Response Times
- Check database query performance
- Review API server resources
- Check for N+1 queries
- Review caching strategy

#### Database Connection Issues
- Check connection pool size
- Review database resources
- Check network connectivity
- Review connection timeout settings

#### Sync Failures
- Check API availability
- Review network connectivity
- Check API key validity
- Review rate limits

---

## 19. Future Enhancements

### Planned Improvements
- Multi-region deployment
- Edge computing support
- Advanced caching strategies
- Machine learning for optimization
- Auto-scaling improvements

### Research Areas
- Serverless architecture
- GraphQL API
- Event-driven architecture
- Microservices migration
- Blockchain integration

