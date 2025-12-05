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
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)
        if run_id and run_id in self.run_subscriptions:
            if websocket in self.run_subscriptions[run_id]:
                self.run_subscriptions[run_id].remove(websocket)
    
    async def broadcast(self, message: dict):
        """Broadcast to all connected clients"""
        for connection in self.active_connections:
            try:
                await connection.send_json(message)
            except:
                if connection in self.active_connections:
                    self.active_connections.remove(connection)
    
    async def send_to_run(self, run_id: str, message: dict):
        """Send message to clients subscribed to specific run"""
        if run_id in self.run_subscriptions:
            for connection in self.run_subscriptions[run_id]:
                try:
                    await connection.send_json(message)
                except:
                    if connection in self.run_subscriptions[run_id]:
                        self.run_subscriptions[run_id].remove(connection)

manager = ConnectionManager()

