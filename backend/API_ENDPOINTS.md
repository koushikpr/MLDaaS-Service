# MLDaaS API Endpoints Reference

Complete API endpoint documentation for MLDaaS backend. All endpoints are prefixed with `/api/v1`.

**Base URL**: `http://localhost:8000` (or your deployment URL)

**Authentication**: 
- When `DISABLE_AUTH=True` (default for testing): No authentication required
- When `DISABLE_AUTH=False`: Include `Authorization: Bearer <api_key>` header

---

## Health Check

### GET `/health`
Check API health status.

**Response:**
```json
{
  "status": "healthy"
}
```

---

## Authentication Endpoints

### POST `/api/v1/auth/register`
Register a new user and get API key.

**Request Body:**
```json
{
  "email": "user@example.com",
  "username": "username",
  "password": "password123"
}
```

**Response:** `201 Created`
```json
{
  "id": "uuid",
  "email": "user@example.com",
  "username": "username",
  "is_active": true,
  "created_at": "2024-01-01T00:00:00"
}
```

**Note:** The API key is generated but not returned in the response. Store it securely after registration.

---

## Projects Endpoints

### POST `/api/v1/projects`
Create a new project.

**Request Body:**
```json
{
  "name": "My ML Project",
  "description": "Project description (optional)"
}
```

**Response:** `201 Created`
```json
{
  "id": "uuid",
  "name": "My ML Project",
  "description": "Project description",
  "user_id": "uuid",
  "created_at": "2024-01-01T00:00:00",
  "updated_at": "2024-01-01T00:00:00"
}
```

**Use Case for CLI/Library:**
- Create project before starting runs
- Organize runs by project

---

### GET `/api/v1/projects`
List all projects.

**Response:** `200 OK`
```json
[
  {
    "id": "uuid",
    "name": "My ML Project",
    "description": "Project description",
    "user_id": "uuid",
    "created_at": "2024-01-01T00:00:00",
    "updated_at": "2024-01-01T00:00:00"
  }
]
```

**Use Case for CLI/Library:**
- List available projects
- Find project ID for creating runs

---

### GET `/api/v1/projects/{project_id}`
Get project details.

**Path Parameters:**
- `project_id` (UUID): Project identifier

**Response:** `200 OK`
```json
{
  "id": "uuid",
  "name": "My ML Project",
  "description": "Project description",
  "user_id": "uuid",
  "created_at": "2024-01-01T00:00:00",
  "updated_at": "2024-01-01T00:00:00"
}
```

---

### PATCH `/api/v1/projects/{project_id}`
Update project.

**Path Parameters:**
- `project_id` (UUID): Project identifier

**Request Body:**
```json
{
  "name": "Updated Project Name",
  "description": "Updated description"
}
```

**Response:** `200 OK`
```json
{
  "id": "uuid",
  "name": "Updated Project Name",
  "description": "Updated description",
  "user_id": "uuid",
  "created_at": "2024-01-01T00:00:00",
  "updated_at": "2024-01-01T00:00:00"
}
```

---

### DELETE `/api/v1/projects/{project_id}`
Delete project.

**Path Parameters:**
- `project_id` (UUID): Project identifier

**Response:** `204 No Content`

---

## Runs Endpoints

### POST `/api/v1/runs`
Create a new run (start tracking an experiment).

**Request Body:**
```json
{
  "run_id": "unique-run-id-123",
  "project_id": "uuid",
  "name": "Experiment Run 1",
  "library": "pytorch",
  "config": {
    "learning_rate": 0.001,
    "batch_size": 32
  },
  "hyperparameters": {
    "epochs": 100,
    "optimizer": "adam"
  },
  "system_info": {
    "python_version": "3.11",
    "cuda_version": "11.8"
  }
}
```

**Response:** `201 Created`
```json
{
  "id": "uuid",
  "run_id": "unique-run-id-123",
  "project_id": "uuid",
  "name": "Experiment Run 1",
  "status": "running",
  "library": "pytorch",
  "created_at": "2024-01-01T00:00:00",
  "completed_at": null,
  "hyperparameters": {
    "epochs": 100,
    "optimizer": "adam"
  },
  "config": {
    "learning_rate": 0.001,
    "batch_size": 32
  }
}
```

**Use Case for CLI/Library:**
- **Primary endpoint for starting experiment tracking**
- Call this when initializing a run
- Store the returned `id` (UUID) for subsequent metric submissions

**Error:** `409 Conflict` if run with same `run_id` and `project_id` already exists

---

### GET `/api/v1/runs`
List runs with filtering and pagination.

**Query Parameters:**
- `project_id` (UUID, optional): Filter by project
- `status` (string, optional): Filter by status (e.g., "running", "completed", "failed")
- `page` (int, default: 1): Page number
- `limit` (int, default: 20, max: 100): Results per page

**Example:** `/api/v1/runs?project_id=uuid&status=running&page=1&limit=20`

**Response:** `200 OK`
```json
{
  "runs": [
    {
      "id": "uuid",
      "run_id": "unique-run-id-123",
      "project_id": "uuid",
      "name": "Experiment Run 1",
      "status": "running",
      "library": "pytorch",
      "created_at": "2024-01-01T00:00:00",
      "completed_at": null,
      "hyperparameters": {}
    }
  ],
  "total": 100,
  "page": 1,
  "limit": 20
}
```

**Use Case for CLI/Library:**
- List all runs for a project
- Check run status
- Find runs by status

---

### GET `/api/v1/runs/{run_id}`
Get run details.

**Path Parameters:**
- `run_id` (UUID): Run identifier (the `id` field, not `run_id`)

**Response:** `200 OK`
```json
{
  "id": "uuid",
  "run_id": "unique-run-id-123",
  "project_id": "uuid",
  "name": "Experiment Run 1",
  "status": "running",
  "library": "pytorch",
  "created_at": "2024-01-01T00:00:00",
  "completed_at": null,
  "hyperparameters": {},
  "config": {}
}
```

**Use Case for CLI/Library:**
- Retrieve run information
- Check current status

---

### PATCH `/api/v1/runs/{run_id}`
Update run (e.g., mark as completed).

**Path Parameters:**
- `run_id` (UUID): Run identifier

**Request Body:**
```json
{
  "status": "completed",
  "completed_at": "2024-01-01T12:00:00",
  "total_logs": 1000,
  "summary": {
    "final_loss": 0.05,
    "final_accuracy": 0.95
  }
}
```

**Response:** `200 OK`
```json
{
  "id": "uuid",
  "run_id": "unique-run-id-123",
  "project_id": "uuid",
  "name": "Experiment Run 1",
  "status": "completed",
  "library": "pytorch",
  "created_at": "2024-01-01T00:00:00",
  "completed_at": "2024-01-01T12:00:00",
  "hyperparameters": {}
}
```

**Use Case for CLI/Library:**
- **Mark run as completed when experiment finishes**
- Update status during run lifecycle
- Add final summary/statistics

---

### DELETE `/api/v1/runs/{run_id}`
Delete run.

**Path Parameters:**
- `run_id` (UUID): Run identifier

**Response:** `204 No Content`

---

## Metrics Endpoints

### POST `/api/v1/metrics`
Create/log a metric for a run.

**Request Body:**
```json
{
  "run_id": "uuid",
  "step": 100,
  "metric_name": "loss",
  "metric_value": 0.5,
  "metric_type": "scalar",
  "metadata": {
    "epoch": 10,
    "batch": 50
  }
}
```

**Response:** `201 Created`
```json
{
  "id": "uuid",
  "run_id": "uuid",
  "step": 100,
  "timestamp": "2024-01-01T00:00:00",
  "metric_name": "loss",
  "metric_value": 0.5,
  "metric_type": "scalar",
  "metadata": {
    "epoch": 10,
    "batch": 50
  }
}
```

**Use Case for CLI/Library:**
- **Primary endpoint for logging metrics during training**
- Call this repeatedly during training loop
- Supports multiple metrics per run (different `metric_name`)
- Can batch multiple metrics in sequence

**Important:** 
- `run_id` here is the UUID returned from `POST /api/v1/runs` (the `id` field)
- `step` is typically the iteration/epoch number
- `metric_value` can be null for non-numeric metrics

---

### GET `/api/v1/metrics`
List metrics with filtering and pagination.

**Query Parameters:**
- `run_id` (UUID, optional): Filter by run
- `metric_name` (string, optional): Filter by metric name
- `page` (int, default: 1): Page number
- `limit` (int, default: 100, max: 1000): Results per page

**Example:** `/api/v1/metrics?run_id=uuid&metric_name=loss&page=1&limit=100`

**Response:** `200 OK`
```json
{
  "metrics": [
    {
      "id": "uuid",
      "run_id": "uuid",
      "step": 100,
      "timestamp": "2024-01-01T00:00:00",
      "metric_name": "loss",
      "metric_value": 0.5,
      "metric_type": "scalar",
      "metadata": {}
    }
  ],
  "total": 1000,
  "page": 1,
  "limit": 100
}
```

**Use Case for CLI/Library:**
- Retrieve metrics for visualization
- Query specific metrics for a run
- Export metrics data

---

### GET `/api/v1/metrics/{metric_id}`
Get metric details.

**Path Parameters:**
- `metric_id` (UUID): Metric identifier

**Response:** `200 OK`
```json
{
  "id": "uuid",
  "run_id": "uuid",
  "step": 100,
  "timestamp": "2024-01-01T00:00:00",
  "metric_name": "loss",
  "metric_value": 0.5,
  "metric_type": "scalar",
  "metadata": {}
}
```

---

## Typical Workflow for CLI/Library

### 1. Initialize Run
```bash
POST /api/v1/runs
{
  "run_id": "experiment-2024-01-01-001",
  "project_id": "project-uuid",
  "name": "Training Run",
  "library": "pytorch",
  "hyperparameters": {...}
}
```
**Store the returned `id` (UUID) for this run**

### 2. Log Metrics During Training
```bash
# In training loop, call repeatedly:
POST /api/v1/metrics
{
  "run_id": "<uuid-from-step-1>",
  "step": epoch,
  "metric_name": "loss",
  "metric_value": current_loss
}

POST /api/v1/metrics
{
  "run_id": "<uuid-from-step-1>",
  "step": epoch,
  "metric_name": "accuracy",
  "metric_value": current_accuracy
}
```

### 3. Update Run Status
```bash
# When training completes:
PATCH /api/v1/runs/<uuid-from-step-1>
{
  "status": "completed",
  "completed_at": "2024-01-01T12:00:00",
  "summary": {...}
}
```

### 4. Query Metrics (Optional)
```bash
GET /api/v1/metrics?run_id=<uuid-from-step-1>&metric_name=loss
```

---

## Error Responses

All endpoints may return:

- `400 Bad Request` - Invalid request data
- `401 Unauthorized` - Authentication required (when `DISABLE_AUTH=False`)
- `404 Not Found` - Resource not found
- `409 Conflict` - Resource already exists (e.g., duplicate run_id)
- `422 Unprocessable Entity` - Validation error
- `500 Internal Server Error` - Server error

**Error Response Format:**
```json
{
  "detail": "Error message"
}
```

---

## API Documentation

Interactive API documentation available at:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

---

## Notes for CLI/Library Implementation

1. **Run ID vs UUID**: 
   - `run_id` is a user-provided string identifier
   - `id` is the UUID returned by the API - use this for subsequent calls

2. **Batching Metrics**: 
   - You can send multiple `POST /api/v1/metrics` requests in sequence
   - Consider batching for performance (send multiple metrics per request cycle)

3. **Error Handling**:
   - Handle 409 Conflict for duplicate runs (run already exists)
   - Implement retry logic for network errors
   - Validate responses before proceeding

4. **Authentication**:
   - When auth is enabled, include `Authorization: Bearer <api_key>` header
   - API key obtained from registration endpoint

5. **Rate Limiting**:
   - Currently no rate limiting implemented
   - Consider implementing client-side throttling for high-frequency metric logging

