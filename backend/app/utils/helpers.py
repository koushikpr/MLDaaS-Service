from typing import Any, Dict
from datetime import datetime
import json

def serialize_json(data: Any) -> Dict:
    """Serialize data to JSON-serializable format"""
    if isinstance(data, datetime):
        return data.isoformat()
    if isinstance(data, dict):
        return {k: serialize_json(v) for k, v in data.items()}
    if isinstance(data, list):
        return [serialize_json(item) for item in data]
    return data

