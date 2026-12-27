"""
WebSocket routes for RichGameiO
"""
import json
import asyncio
from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Depends, HTTPException
from typing import Dict, Any
import logging

from .connection_manager import connection_manager, event_broadcaster
from backend.api.routes.auth import verify_token

logger = logging.getLogger(__name__)
router = APIRouter()

@router.websocket("/ws/{user_id}")
async def websocket_endpoint(websocket: WebSocket, user_id: int):
    """WebSocket endpoint for real-time game updates"""
    await connection_manager.connect(websocket, user_id)
    
    try:
        while True:
            # Receive message from client
            data = await websocket.receive_text()
            
            try:
                message = json.loads(data)
                await handle_websocket_message(user_id, message)
            except json.JSONDecodeError:
                await connection_manager.send_personal_message(user_id, {
                    "type": "error",
                    "message": "Invalid JSON format"
                })
            except Exception as e:
                logger.error(f"Error handling message from user {user_id}: {e}")
                await connection_manager.send_personal_message(user_id, {
                    "type": "error",
                    "message": "Error processing message"
                })
                
    except WebSocketDisconnect:
        await connection_manager.disconnect(user_id)
    except Exception as e:
        logger.error(f"WebSocket error for user {user_id}: {e}")
        await connection_manager.disconnect(user_id)

async def handle_websocket_message(user_id: int, message: Dict[str, Any]):
    """Handle incoming WebSocket messages from clients"""
    message_type = message.get("type")
    
    if message_type == "ping":
        # Respond to ping with pong
        await connection_manager.send_personal_message(user_id, {
            "type": "pong",
            "timestamp": message.get("timestamp")
        })
    
    elif message_type == "join_room":
        room = message.get("room")
        if room:
            await connection_manager.join_room(user_id, room)
    
    elif message_type == "leave_room":
        room = message.get("room")
        if room:
            await connection_manager.leave_room(user_id, room)
    
    elif message_type == "request_game_state":
        # Send current game state
        await send_game_state_update(user_id)
    
    elif message_type == "request_leaderboard":
        # Send current leaderboard
        await send_leaderboard_update(user_id)
    
    else:
        await connection_manager.send_personal_message(user_id, {
            "type": "error",
            "message": f"Unknown message type: {message_type}"
        })

async def send_game_state_update(user_id: int):
    """Send current game state to user"""
    # This would typically fetch from database
    game_state = {
        "type": "game_state",
        "data": {
            "connected_users": connection_manager.get_connected_users_count(),
            "active_events": [],  # Fetch from database
            "market_prices": {},  # Fetch from database
            "user_stats": {}  # Fetch user-specific stats
        }
    }
    
    await connection_manager.send_personal_message(user_id, game_state)

async def send_leaderboard_update(user_id: int):
    """Send current leaderboard to user"""
    # Mock leaderboard data
    leaderboard = [
        {"rank": 1, "username": "CryptoKing", "balance": 1000000},
        {"rank": 2, "username": "MiningMaster", "balance": 750000},
        {"rank": 3, "username": "BusinessTycoon", "balance": 500000},
    ]
    
    await connection_manager.send_personal_message(user_id, {
        "type": "leaderboard",
        "data": {"leaderboard": leaderboard}
    })

# HTTP endpoints for WebSocket management
@router.get("/ws/stats")
async def get_websocket_stats():
    """Get WebSocket connection statistics"""
    return {
        "connected_users": connection_manager.get_connected_users_count(),
        "active_rooms": len(connection_manager.rooms),
        "total_rooms": list(connection_manager.rooms.keys())
    }

@router.post("/ws/broadcast")
async def broadcast_message(message: Dict[str, Any]):
    """Broadcast a message to all connected users (admin only)"""
    # TODO: Add admin authentication
    await connection_manager.broadcast_to_all(message)
    return {"success": True, "message": "Message broadcasted"}

@router.post("/ws/broadcast/room/{room}")
async def broadcast_to_room(room: str, message: Dict[str, Any]):
    """Broadcast a message to a specific room"""
    # TODO: Add authentication and room permissions
    await connection_manager.broadcast_to_room(room, message)
    return {"success": True, "message": f"Message broadcasted to room: {room}"}

# Background task to send periodic updates
async def periodic_updates():
    """Send periodic updates to all connected users"""
    while True:
        try:
            # Send market updates every 30 seconds
            market_data = {
                "RCOIN": {"price": 1.0, "change": 0.0},
                "BTC": {"price": 45000.0, "change": 2.5},
                "ETH": {"price": 3000.0, "change": 1.8},
                "TON": {"price": 2.5, "change": 5.2}
            }
            
            await event_broadcaster.broadcast_market_update(market_data)
            
            # Send connected users count
            await connection_manager.broadcast_to_all({
                "type": "stats_update",
                "data": {
                    "connected_users": connection_manager.get_connected_users_count()
                }
            })
            
            await asyncio.sleep(30)  # Wait 30 seconds
            
        except Exception as e:
            logger.error(f"Error in periodic updates: {e}")
            await asyncio.sleep(60)  # Wait longer on error

# Start background task when module is imported
# Note: In production, this should be started from the main application
asyncio.create_task(periodic_updates())

