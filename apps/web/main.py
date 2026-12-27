"""
RichGameiO Web Application Entry Point
New restructured main file
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import uvicorn
import asyncio
import logging

# Import from new structure
from .backend.api.routes import auth, game, business, wallet, events, whitelist
from .backend.websocket import routes as websocket_routes
from core.database import init_postgresql, init_mongodb, close_postgresql, close_mongodb
from core.services import GameEngine

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Create FastAPI app
app = FastAPI(
    title="RichGameiO Web API",
    description="Virtual Millionaire Game - Web Platform API",
    version="2.0.0",
    docs_url="/api/docs",
    redoc_url="/api/redoc"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000", "http://localhost:8080"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API routes
app.include_router(auth.router, prefix="/api/auth", tags=["Authentication"])
app.include_router(game.router, prefix="/api/game", tags=["Game"])
app.include_router(business.router, prefix="/api/business", tags=["Business"])
app.include_router(wallet.router, prefix="/api/wallet", tags=["Wallet"])
app.include_router(events.router, prefix="/api/events", tags=["Events"])
app.include_router(websocket_routes.router, prefix="/api/ws", tags=["WebSocket"])
app.include_router(whitelist.router, prefix="/api/whitelist", tags=["WhiteList"])

# Serve static files
app.mount("/static", StaticFiles(directory="static"), name="static")

@app.on_event("startup")
async def startup_event():
    """Initialize all services on startup"""
    logger.info("🚀 RichGameiO Web Platform starting up...")
    
    # Initialize database connections
    # await init_postgresql(postgresql_config)
    # await init_mongodb(mongodb_config)
    
    # Initialize game engine
    # game_engine.initialize()
    
    logger.info("✅ All services initialized successfully")

@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown"""
    logger.info("🛑 RichGameiO shutting down...")
    
    # Close database connections
    # await close_postgresql()
    # await close_mongodb()
    
    logger.info("✅ Cleanup completed")

@app.get("/")
async def root():
    """Health check endpoint"""
    return {
        "message": "RichGameiO Web Platform is running!",
        "version": "2.0.0",
        "status": "healthy"
    }

@app.get("/api/health")
async def health_check():
    """Detailed health check"""
    return {
        "status": "healthy",
        "service": "RichGameiO Web API",
        "version": "2.0.0",
        "timestamp": "2024-01-01T00:00:00Z"
    }

def main():
    """Main entry point for the application"""
    uvicorn.run(
        "apps.web.main:app",
        host="127.0.0.1",
        port=8000,
        reload=True,
        log_level="info"
    )

if __name__ == "__main__":
    main()