# API Interface Specification - MLDaaS

## Overview
This document specifies the API interface between the Python CLI/library and the FastAPI backend service. It defines how local-first operations integrate with cloud sync capabilities.

---

## 1. Architecture Overview

### Communication Flow
```
┌─────────────────┐
│  Python Library │
│  (Local-First)  │
└────────┬────────┘
         │
         │ Background Sync Thread
         │ (Optional, when sync=True)
         ▼
┌─────────────────┐
│  Sync Service   │
│  (Background)   │
└────────┬────────┘
         │
         │ HTTPS REST API
         │ WebSocket (real-time)
         ▼
┌─────────────────┐
│  FastAPI Backend│
│  (Cloud)        │
└─────────────────┘
```

### Design Principles
1. **Local-First**: All operations work offline, sync is optional
2. **Background Sync**: Non-blocking, doesn't affect user workflow
3. **Graceful Degradation**: Works even if API is unavailable
4. **Retry Logic**: Automatic retry for failed syncs
5. **Batching**: Efficient batching of metrics for sync

---

## 2. Authentication

### API Key Management

#### Storage
- **Location**: `~/.mldaas/config.json`
- **Format**:
```json
{
  "api_key": "sk_live_...",
  "api_url": "https://api.mldaas.com",
  "sync_enabled": true,
  "user_id": "user-123"
}
```

#### Security
- API keys stored in user's home directory (not in code)
- Encrypted storage option (future enhancement)
- Never log or expose API keys

#### Authentication Flow
```python
# In mldaas/core.py init()
if sync and api_key:
    # Load API key from config or parameter
    sync_service = SyncService(api_url, api_key)
    sync_service.authenticate()  # POST /api/v1/auth/verify
```

### JWT Token Flow (Future)
1. User provides API key
2. Backend validates and returns JWT token
3. JWT used for subsequent requests
4. Token refresh mechanism

---

## 3. Sync Service Specification

### Background Thread Implementation

#### Class Structure
```python
# mldaas/sync.py
class SyncService:
    def __init__(self, api_url: str, api_key: str):
        self.api_url = api_url
        self.api_key = api_key
        self.sync_queue = queue.Queue()
        self.sync_thread = threading.Thread(target=self._sync_worker, daemon=True)
        self.sync_thread.start()
        self.retry_delay = 5  # seconds
        self.max_retries = 3
```

#### Sync Queue
- Thread-safe queue for pending sync operations
- Items queued: `{'type': 'metric'|'run'|'model', 'data': {...}, 'timestamp': ...}`
- Automatic retry on failure
- Exponential backoff for retries

#### Worker Thread
```python
def _sync_worker(self):
    """Background worker that syncs to cloud"""
    while True:
        try:
            item = self.sync_queue.get(timeout=1)
            self._sync_to_cloud(item)
        except queue.Empty:
            continue
        except Exception as e:
            # Retry later
            self.sync_queue.put(item)
            time.sleep(self.retry_delay)
```

---

## 4. API Endpoints for Sync

### 4.1 Run Registration
**Endpoint**: `POST /api/v1/runs`

**When Called**: During `mldaas.init()` if sync enabled

**Request**:
```json
{
  "run_id": "20251204_152648",
  "project": "my-project",
  "name": "experiment-1",
  "library": "pytorch",
  "config": {...},
  "start_time": "2025-12-04T15:26:48Z"
}
```

**Response**:
```json
{
  "success": true,
  "data": {
    "run_id": "20251204_152648",
    "cloud_id": "run-cloud-123",
    "sync_status": "active"
  }
}
```

**Error Handling**:
- Network errors: Queue for retry
- 401 Unauthorized: Disable sync, log warning
- 409 Conflict: Run already exists, continue
- Other errors: Queue for retry

---

### 4.2 Metrics Sync
**Endpoint**: `POST /api/v1/runs/{run_id}/metrics`

**When Called**: During `mldaas.log()` if sync enabled (batched)

**Batching Strategy**:
- Batch metrics every N metrics (default: 10)
- Or batch every T seconds (default: 30)
- Send batch when either condition met

**Request**:
```json
{
  "metrics": [
    {"step": 0, "accuracy": 0.85, "loss": 0.5, "_timestamp": 1234567890},
    {"step": 1, "accuracy": 0.90, "loss": 0.3, "_timestamp": 1234567891}
  ]
}
```

**Response**:
```json
{
  "success": true,
  "data": {
    "synced_count": 2,
    "last_synced_step": 1
  }
}
```

---

### 4.3 Run Completion
**Endpoint**: `PATCH /api/v1/runs/{run_id}`

**When Called**: During `mldaas.finish()`

**Request**:
```json
{
  "status": "completed",
  "end_time": "2025-12-04T17:30:00Z",
  "total_logs": 100,
  "summary": {...}
}
```

**Response**:
```json
{
  "success": true,
  "data": {
    "run_id": "20251204_152648",
    "status": "completed",
    "synced_at": "2025-12-04T17:30:05Z"
  }
}
```

---

### 4.4 Model Registration
**Endpoint**: `POST /api/v1/models`

**When Called**: During `mldaas.wrap()` if sync enabled

**Request**:
```json
{
  "run_id": "20251204_152648",
  "name": "LinearRegression",
  "library": "sklearn",
  "input_spec": [...],
  "output_spec": [...],
  "wrapper_description": {...}
}
```

**Response**:
```json
{
  "success": true,
  "data": {
    "model_id": "model-123",
    "registered_at": "2025-12-04T17:30:00Z"
  }
}
```

---

## 5. WebSocket Protocol (Real-Time Updates)

### Connection
**URL**: `wss://api.mldaas.com/ws?token={jwt_token}`

### Message Types

#### Subscribe to Run
```json
{
  "type": "subscribe",
  "channel": "run_updates",
  "run_id": "20251204_152648"
}
```

#### Metrics Update (Server → Client)
```json
{
  "type": "metrics_update",
  "run_id": "20251204_152648",
  "metrics": {
    "step": 10,
    "accuracy": 0.95,
    "loss": 0.15
  },
  "timestamp": "2025-12-04T15:27:00Z"
}
```

#### Run Status Update
```json
{
  "type": "run_status",
  "run_id": "20251204_152648",
  "status": "running",
  "progress": 0.65
}
```

### Implementation in Library
```python
# Optional: Real-time streaming (future enhancement)
class WebSocketClient:
    def __init__(self, api_url, api_key):
        self.ws = None
        self.api_url = api_url
        self.api_key = api_key
    
    def connect(self):
        # Connect to WebSocket
        # Subscribe to run updates
        pass
    
    def on_message(self, message):
        # Handle real-time updates
        # Update local state if needed
        pass
```

---

## 6. Error Handling and Retry Logic

### Retry Strategy
```python
class RetryPolicy:
    max_retries = 3
    base_delay = 5  # seconds
    max_delay = 300  # 5 minutes
    exponential_base = 2
    
    def get_delay(self, attempt):
        delay = min(
            self.base_delay * (self.exponential_base ** attempt),
            self.max_delay
        )
        return delay
```

### Error Categories

#### Transient Errors (Retry)
- Network timeouts
- 503 Service Unavailable
- 429 Too Many Requests
- Connection errors

#### Permanent Errors (Don't Retry)
- 401 Unauthorized (disable sync)
- 404 Not Found (log warning)
- 400 Bad Request (log error, don't retry)

#### Handling
```python
def _sync_to_cloud(self, item):
    for attempt in range(self.max_retries):
        try:
            response = requests.post(url, json=item['data'], timeout=10)
            response.raise_for_status()
            return  # Success
        except requests.Timeout:
            # Retry with backoff
            time.sleep(self.get_delay(attempt))
        except requests.HTTPError as e:
            if e.response.status_code == 401:
                # Disable sync permanently
                self.disable_sync()
                return
            # Retry for other HTTP errors
            time.sleep(self.get_delay(attempt))
    # Max retries reached, queue for later
    self.sync_queue.put(item)
```

---

## 7. Local-First Fallback Behavior

### Offline Mode
- All operations work without internet
- Data saved locally only
- Sync queue accumulates items
- Sync resumes when online

### Sync Failure Handling
```python
# In mldaas/core.py log()
try:
    if sync_enabled:
        sync_service.queue_sync(run_id, metrics)
except Exception as e:
    # Log warning but continue
    logger.warning(f"Sync failed, will retry: {e}")
    # Data still saved locally
```

### Conflict Resolution
- **Strategy**: Last-write-wins (local takes precedence)
- **Detection**: Compare timestamps
- **Resolution**: Merge if possible, otherwise use local

---

## 8. Configuration

### Environment Variables
```bash
MLDAAS_API_URL=https://api.mldaas.com
MLDAAS_API_KEY=sk_live_...
MLDAAS_SYNC_ENABLED=true
MLDAAS_SYNC_BATCH_SIZE=10
MLDAAS_SYNC_BATCH_INTERVAL=30
```

### Config File
**Location**: `~/.mldaas/config.json`
```json
{
  "api_url": "https://api.mldaas.com",
  "api_key": "sk_live_...",
  "sync_enabled": true,
  "sync_batch_size": 10,
  "sync_batch_interval": 30,
  "retry_max_attempts": 3,
  "retry_base_delay": 5
}
```

---

## 9. API Request/Response Formats

### Standard Request Headers
```
Authorization: Bearer {api_key}
Content-Type: application/json
User-Agent: MLDaaS-Python/0.1.0
X-Client-Version: 0.1.0
```

### Standard Response Format
```json
{
  "success": true,
  "data": {...},
  "error": null,
  "message": "Operation successful"
}
```

### Error Response Format
```json
{
  "success": false,
  "data": null,
  "error": {
    "code": "ERROR_CODE",
    "message": "Error message",
    "details": {...}
  }
}
```

---

## 10. Rate Limiting

### Limits
- **General**: 100 requests/minute per API key
- **Metrics Sync**: 10 requests/minute per run
- **Bulk Operations**: 5 requests/minute

### Headers
```
X-RateLimit-Limit: 100
X-RateLimit-Remaining: 95
X-RateLimit-Reset: 1609459200
```

### Handling
- Respect rate limits
- Implement exponential backoff
- Queue requests when limit reached

---

## 11. Data Synchronization Strategy

### Initial Sync
- On `init()`: Register run with backend
- Upload run metadata
- Start background sync thread

### Incremental Sync
- During `log()`: Queue metrics for batch sync
- Batch and send periodically
- Track last synced step

### Final Sync
- On `finish()`: Sync all remaining metrics
- Upload final summary
- Mark run as completed

### Model Sync
- On `wrap()`: Register model with backend
- Upload model metadata
- Link model to run

---

## 12. Implementation Checklist

### Phase 1: Basic Sync
- [ ] SyncService class implementation
- [ ] Background thread worker
- [ ] Run registration endpoint
- [ ] Metrics batch sync endpoint
- [ ] Error handling and retry logic

### Phase 2: Enhanced Sync
- [ ] WebSocket real-time updates
- [ ] Conflict resolution
- [ ] Offline queue management
- [ ] Sync status tracking

### Phase 3: Advanced Features
- [ ] JWT token authentication
- [ ] Encrypted API key storage
- [ ] Sync analytics and monitoring
- [ ] Multi-user support

---

## 13. Testing Strategy

### Unit Tests
- SyncService queue operations
- Retry logic
- Error handling
- Batching logic

### Integration Tests
- End-to-end sync flow
- Offline/online transitions
- Conflict resolution
- Rate limiting

### Performance Tests
- Sync throughput
- Queue size limits
- Memory usage
- Network efficiency

---

## 14. Security Considerations

### API Key Security
- Never log API keys
- Store in user's home directory (not in code)
- Support encrypted storage (future)
- Rotate keys periodically

### Data Privacy
- User data encrypted in transit (HTTPS)
- Option for encrypted storage at rest
- GDPR compliance considerations
- Data retention policies

### Authentication
- Secure API key validation
- JWT token expiration
- Refresh token mechanism
- Multi-factor authentication (future)

---

## 15. Monitoring and Observability

### Metrics to Track
- Sync success/failure rates
- Sync latency
- Queue size
- Retry counts
- API errors by type

### Logging
- Sync operations (info level)
- Errors (error level)
- Retries (warning level)
- Performance metrics (debug level)

### Alerts
- High failure rates
- Queue backup
- API unavailability
- Authentication failures

---

## 16. Migration Path

### From Local-Only to Cloud-Sync

1. **Enable Sync**:
   ```python
   mldaas.init(project="my-project", sync=True, api_key="...")
   ```

2. **Existing Runs**:
   - Option to sync historical runs
   - Batch upload existing data
   - Verify sync completion

3. **Gradual Migration**:
   - Start with new runs only
   - Gradually sync old runs
   - Monitor sync performance

---

## 17. API Versioning

### Version Strategy
- URL-based: `/api/v1/`
- Header-based: `X-API-Version: 1`
- Backward compatibility maintained

### Deprecation
- 6-month notice for breaking changes
- Deprecation headers in responses
- Migration guides provided

---

## 18. Future Enhancements

### Planned Features
- Real-time bidirectional sync
- Multi-device synchronization
- Collaborative features
- Advanced conflict resolution
- Sync analytics dashboard

### Research Areas
- Peer-to-peer sync
- Blockchain-based verification
- Federated learning integration
- Edge computing support

