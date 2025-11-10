"""
WebSocket handler for real-time streaming
"""

import asyncio
import logging
from typing import Dict, Set
from fastapi import WebSocket


logger = logging.getLogger(__name__)


class WebSocketManager:
    """
    Manage WebSocket connections for real-time streaming.
    """
    
    def __init__(self):
        """Initialize WebSocket manager."""
        self.active_connections: Set[WebSocket] = set()
        self.connection_data: Dict[WebSocket, Dict] = {}
    
    async def connect(self, websocket: WebSocket):
        """
        Accept new WebSocket connection.
        
        Args:
            websocket: WebSocket connection
        """
        await websocket.accept()
        self.active_connections.add(websocket)
        self.connection_data[websocket] = {
            "connected_at": asyncio.get_event_loop().time(),
            "messages_sent": 0,
            "messages_received": 0
        }
        logger.info(f"WebSocket connected. Total connections: {len(self.active_connections)}")
    
    async def disconnect(self, websocket: WebSocket):
        """
        Disconnect WebSocket.
        
        Args:
            websocket: WebSocket connection
        """
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)
        
        if websocket in self.connection_data:
            del self.connection_data[websocket]
        
        logger.info(f"WebSocket disconnected. Total connections: {len(self.active_connections)}")
    
    async def send_personal_message(self, message: str, websocket: WebSocket):
        """
        Send message to specific connection.
        
        Args:
            message: Message to send
            websocket: Target WebSocket
        """
        try:
            await websocket.send_text(message)
            if websocket in self.connection_data:
                self.connection_data[websocket]["messages_sent"] += 1
        except Exception as e:
            logger.error(f"Failed to send message: {e}")
            await self.disconnect(websocket)
    
    async def broadcast(self, message: str):
        """
        Broadcast message to all connections.
        
        Args:
            message: Message to broadcast
        """
        disconnected = []
        
        for connection in self.active_connections:
            try:
                await connection.send_text(message)
                if connection in self.connection_data:
                    self.connection_data[connection]["messages_sent"] += 1
            except Exception as e:
                logger.error(f"Failed to broadcast to connection: {e}")
                disconnected.append(connection)
        
        # Remove disconnected connections
        for connection in disconnected:
            await self.disconnect(connection)
    
    async def disconnect_all(self):
        """Disconnect all active connections."""
        for connection in list(self.active_connections):
            try:
                await connection.close()
            except:
                pass
            await self.disconnect(connection)
        
        logger.info("All WebSocket connections closed")
    
    def get_active_connections(self) -> int:
        """Get number of active connections."""
        return len(self.active_connections)
    
    def get_connection_stats(self, websocket: WebSocket) -> Dict:
        """
        Get statistics for a connection.
        
        Args:
            websocket: WebSocket connection
            
        Returns:
            Connection statistics
        """
        return self.connection_data.get(websocket, {})
