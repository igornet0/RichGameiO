"""
WebSocket Connection Manager for RichGameiO
Handles real-time connections and message broadcasting
"""
import json
import asyncio
from typing import Dict, List, Set, Any, Optional
from fastapi import WebSocket, WebSocketDisconnect
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

class ConnectionManager:
    """Manages WebSocket connections for real-time game updates"""
    
    def __init__(self):
        # Active connections by user ID
        self.active_connections: Dict[int, WebSocket] = {}
        
        # User sessions with metadata
        self.user_sessions: Dict[int, Dict[str, Any]] = {}
        
        # Room-based connections (for future multiplayer features)
        self.rooms: Dict[str, Set[int]] = {}
    
    async def connect(self, websocket: WebSocket, user_id: int):
        """Accept a new WebSocket connection"""
        await websocket.accept()
        
        # Disconnect existing connection if any
        if user_id in self.active_connections:
            await self.disconnect(user_id)
        
        self.active_connections[user_id] = websocket
        self.user_sessions[user_id] = {
            "connected_at": datetime.utcnow(),
            "last_activity": datetime.utcnow(),
            "ip_address": websocket.client.host if websocket.client else "unknown"
        }
        
        logger.info(f"User {user_id} connected via WebSocket")
        
        # Send welcome message
        await self.send_personal_message(user_id, {
            "type": "connection_established",
            "message": "Connected to RichGameiO real-time updates",
            "timestamp": datetime.utcnow().isoformat()
        })
        
        # Send current game state
        await self.send_initial_state(user_id)
    
    async def disconnect(self, user_id: int):
        """Disconnect a user"""
        if user_id in self.active_connections:
            try:
                await self.active_connections[user_id].close()
            except:
                pass  # Connection might already be closed
            
            del self.active_connections[user_id]
            
            if user_id in self.user_sessions:
                del self.user_sessions[user_id]
            
            # Remove from all rooms
            for room_users in self.rooms.values():
                room_users.discard(user_id)
            
            logger.info(f"User {user_id} disconnected from WebSocket")
    
    async def send_personal_message(self, user_id: int, message: Dict[str, Any]):
        """Send a message to a specific user"""
        if user_id in self.active_connections:
            try:
                websocket = self.active_connections[user_id]
                await websocket.send_text(json.dumps(message))
                
                # Update last activity
                if user_id in self.user_sessions:
                    self.user_sessions[user_id]["last_activity"] = datetime.utcnow()
                
            except WebSocketDisconnect:
                await self.disconnect(user_id)
            except Exception as e:
                logger.error(f"Error sending message to user {user_id}: {e}")
                await self.disconnect(user_id)
    
    async def broadcast_to_all(self, message: Dict[str, Any]):
        """Broadcast a message to all connected users"""
        if not self.active_connections:
            return
        
        message["timestamp"] = datetime.utcnow().isoformat()
        disconnected_users = []
        
        for user_id, websocket in self.active_connections.items():
            try:
                await websocket.send_text(json.dumps(message))
            except WebSocketDisconnect:
                disconnected_users.append(user_id)
            except Exception as e:
                logger.error(f"Error broadcasting to user {user_id}: {e}")
                disconnected_users.append(user_id)
        
        # Clean up disconnected users
        for user_id in disconnected_users:
            await self.disconnect(user_id)
    
    async def broadcast_to_room(self, room: str, message: Dict[str, Any]):
        """Broadcast a message to all users in a specific room"""
        if room not in self.rooms:
            return
        
        message["timestamp"] = datetime.utcnow().isoformat()
        disconnected_users = []
        
        for user_id in self.rooms[room]:
            if user_id in self.active_connections:
                try:
                    websocket = self.active_connections[user_id]
                    await websocket.send_text(json.dumps(message))
                except WebSocketDisconnect:
                    disconnected_users.append(user_id)
                except Exception as e:
                    logger.error(f"Error broadcasting to user {user_id} in room {room}: {e}")
                    disconnected_users.append(user_id)
        
        # Clean up disconnected users
        for user_id in disconnected_users:
            await self.disconnect(user_id)
    
    async def join_room(self, user_id: int, room: str):
        """Add user to a room"""
        if room not in self.rooms:
            self.rooms[room] = set()
        
        self.rooms[room].add(user_id)
        
        await self.send_personal_message(user_id, {
            "type": "room_joined",
            "room": room,
            "message": f"Joined room: {room}"
        })
    
    async def leave_room(self, user_id: int, room: str):
        """Remove user from a room"""
        if room in self.rooms:
            self.rooms[room].discard(user_id)
            
            # Remove empty rooms
            if not self.rooms[room]:
                del self.rooms[room]
            
            await self.send_personal_message(user_id, {
                "type": "room_left",
                "room": room,
                "message": f"Left room: {room}"
            })
    
    async def send_initial_state(self, user_id: int):
        """Send initial game state to newly connected user"""
        # This would typically fetch from database
        initial_state = {
            "type": "initial_state",
            "data": {
                "connected_users": len(self.active_connections),
                "active_rooms": list(self.rooms.keys()),
                "server_time": datetime.utcnow().isoformat()
            }
        }
        
        await self.send_personal_message(user_id, initial_state)
    
    def get_connected_users_count(self) -> int:
        """Get number of connected users"""
        return len(self.active_connections)
    
    def get_user_session_info(self, user_id: int) -> Optional[Dict[str, Any]]:
        """Get session information for a user"""
        return self.user_sessions.get(user_id)
    
    def is_user_connected(self, user_id: int) -> bool:
        """Check if user is connected"""
        return user_id in self.active_connections

# Global connection manager instance
connection_manager = ConnectionManager()


class GameEventBroadcaster:
    """Handles broadcasting of game events"""
    
    def __init__(self, manager: ConnectionManager):
        self.manager = manager
    
    async def broadcast_world_event(self, event: Dict[str, Any]):
        """Broadcast a world event to all users"""
        message = {
            "type": "world_event",
            "data": event
        }
        await self.manager.broadcast_to_all(message)
    
    async def broadcast_market_update(self, market_data: Dict[str, Any]):
        """Broadcast market price updates"""
        message = {
            "type": "market_update",
            "data": market_data
        }
        await self.manager.broadcast_to_all(message)
    
    async def notify_user_purchase(self, user_id: int, purchase_data: Dict[str, Any]):
        """Notify user of successful purchase"""
        message = {
            "type": "purchase_success",
            "data": purchase_data
        }
        await self.manager.send_personal_message(user_id, message)
    
    async def notify_user_profit(self, user_id: int, profit_data: Dict[str, Any]):
        """Notify user of profit collection"""
        message = {
            "type": "profit_collected",
            "data": profit_data
        }
        await self.manager.send_personal_message(user_id, message)
    
    async def broadcast_leaderboard_update(self, leaderboard: List[Dict[str, Any]]):
        """Broadcast leaderboard updates"""
        message = {
            "type": "leaderboard_update",
            "data": {"leaderboard": leaderboard}
        }
        await self.manager.broadcast_to_all(message)

# Global event broadcaster
event_broadcaster = GameEventBroadcaster(connection_manager)

