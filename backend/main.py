"""
RichGameiO Web Backend - Main FastAPI Application
"""
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import uvicorn

from backend.api.routes import auth, game, business, wallet, events, whitelist
from backend.websocket import routes as websocket_routes
from backend.core.config import settings

# Create FastAPI app
app = FastAPI(
    title="RichGameiO API",
    description="Virtual Millionaire Game API",
    version="1.0.0",
    docs_url="/api/docs",
    redoc_url="/api/redoc"
)

# CORS middleware for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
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

# Serve static files (frontend build)
app.mount("/static", StaticFiles(directory="static"), name="static")

# Serve WhiteList page
@app.get("/whitelist")
async def whitelist_page():
    """Serve WhiteList registration page"""
    from fastapi.responses import FileResponse
    return FileResponse("static/whitelist.html")

@app.on_event("startup")
async def startup_event():
    """Initialize database and services on startup"""
    print("🚀 RichGameiO API starting up...")
    # TODO: Initialize database connections
    # await init_db()

@app.get("/")
async def root():
    """Health check endpoint"""
    return {"message": "RichGameiO API is running!", "version": "1.0.0"}

@app.get("/api/health")
async def health_check():
    """Detailed health check"""
    return {
        "status": "healthy",
        "service": "RichGameiO API",
        "version": "1.0.0"
    }

if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.DEBUG,
        log_level="info"
    )

