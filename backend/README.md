# MLDaaS Backend

FastAPI backend service for MLDaaS (Machine Learning Data as a Service).

## Overview

This is the backend service component of the self-hostable MLDaaS cluster. It provides REST APIs, WebSocket support, and database management for ML experiment tracking and monitoring.

## Tech Stack

- **Framework**: FastAPI
- **Database**: PostgreSQL
- **ORM**: SQLAlchemy
- **Migrations**: Alembic
- **Cache**: Redis
- **Container**: Docker

## Project Structure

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
│   ├── schemas/             # Pydantic schemas
│   ├── api/                 # API routes
│   ├── services/            # Business logic
│   ├── websocket/           # WebSocket handlers
│   └── utils/               # Utilities
├── migrations/              # Alembic migrations
├── tests/                   # Tests
└── scripts/                 # Utility scripts
```

## Getting Started

See `Backend.md` in the root directory for complete development guide.

## Deployment

This backend is designed to be deployed as part of a Kubernetes cluster alongside:
- PostgreSQL database
- Redis cache
- Frontend dashboard

See deployment documentation for Kubernetes/Helm charts.

