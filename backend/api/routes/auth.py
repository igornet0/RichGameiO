"""
Authentication API routes for RichGameiO
"""
from fastapi import APIRouter, HTTPException, Depends, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel
from typing import Optional
import jwt
from datetime import datetime, timedelta

from backend.core.config import settings

router = APIRouter()
security = HTTPBearer()

class UserLogin(BaseModel):
    username: str
    wallet_address: Optional[str] = None
    telegram_id: Optional[int] = None

class UserRegister(BaseModel):
    username: str
    wallet_address: Optional[str] = None
    telegram_id: Optional[int] = None

class Token(BaseModel):
    access_token: str
    token_type: str
    expires_in: int

def create_access_token(data: dict):
    """Create JWT access token"""
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
    return encoded_jwt

def verify_token(credentials: HTTPAuthorizationCredentials = Depends(security)):
    """Verify JWT token"""
    try:
        payload = jwt.decode(credentials.credentials, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        username: str = payload.get("sub")
        if username is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Could not validate credentials",
                headers={"WWW-Authenticate": "Bearer"},
            )
        return username
    except jwt.PyJWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )

@router.post("/register", response_model=Token)
async def register(user_data: UserRegister):
    """Register new user"""
    # TODO: Check if username already exists
    # TODO: Create user in database
    # TODO: Create user portfolio
    
    # Mock registration
    access_token = create_access_token(data={"sub": user_data.username})
    
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "expires_in": settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60
    }

@router.post("/login", response_model=Token)
async def login(user_data: UserLogin):
    """Login user"""
    # TODO: Verify user credentials
    # TODO: Check user exists in database
    
    # Mock login
    access_token = create_access_token(data={"sub": user_data.username})
    
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "expires_in": settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60
    }

@router.get("/me")
async def get_current_user(current_user: str = Depends(verify_token)):
    """Get current user info"""
    # TODO: Get user from database
    
    # Mock user data
    return {
        "username": current_user,
        "balance_rcoin": 1000,
        "wallet_address": "0:abc123...",
        "created_at": "2024-01-01T00:00:00",
        "last_active": datetime.utcnow().isoformat()
    }

@router.post("/logout")
async def logout(current_user: str = Depends(verify_token)):
    """Logout user (invalidate token)"""
    # TODO: Add token to blacklist
    return {"message": "Successfully logged out"}

