"""
WhiteList API routes for RichGameiO
"""
from fastapi import APIRouter, HTTPException, BackgroundTasks
from pydantic import BaseModel, EmailStr
from typing import Optional
from datetime import datetime
import logging

logger = logging.getLogger(__name__)
router = APIRouter()

class WhiteListApplication(BaseModel):
    firstName: str
    lastName: Optional[str] = None
    email: EmailStr
    telegram: Optional[str] = None
    discord: Optional[str] = None
    twitter: Optional[str] = None
    category: str  # early_adopter, community, blockchain, streamer
    experience: Optional[str] = None
    motivation: str
    referral: Optional[str] = None

class WhiteListResponse(BaseModel):
    success: bool
    message: str
    application_id: Optional[str] = None

# In-memory storage for demo (use database in production)
applications = []

@router.post("/apply", response_model=WhiteListResponse)
async def submit_whitelist_application(
    application: WhiteListApplication,
    background_tasks: BackgroundTasks
):
    """Submit WhiteList application"""
    try:
        # Validate category
        valid_categories = ["early_adopter", "community", "blockchain", "streamer"]
        if application.category not in valid_categories:
            raise HTTPException(status_code=400, detail="Invalid category")
        
        # Check if email already exists
        existing_app = next((app for app in applications if app["email"] == application.email), None)
        if existing_app:
            raise HTTPException(status_code=400, detail="Email already registered")
        
        # Generate application ID
        application_id = f"WL_{len(applications) + 1:06d}"
        
        # Create application record
        app_data = {
            "id": application_id,
            "firstName": application.firstName,
            "lastName": application.lastName,
            "email": application.email,
            "telegram": application.telegram,
            "discord": application.discord,
            "twitter": application.twitter,
            "category": application.category,
            "experience": application.experience,
            "motivation": application.motivation,
            "referral": application.referral,
            "status": "pending",
            "submitted_at": datetime.utcnow().isoformat(),
            "bonus_amount": get_category_bonus(application.category)
        }
        
        applications.append(app_data)
        
        # Send confirmation email (background task)
        background_tasks.add_task(
            send_confirmation_email,
            application.email,
            application.firstName,
            application_id,
            application.category
        )
        
        logger.info(f"WhiteList application submitted: {application_id}")
        
        return WhiteListResponse(
            success=True,
            message="Заявка успешно отправлена! Мы рассмотрим её в течение 48 часов.",
            application_id=application_id
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error processing WhiteList application: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")

@router.get("/status/{application_id}")
async def get_application_status(application_id: str):
    """Get WhiteList application status"""
    app = next((app for app in applications if app["id"] == application_id), None)
    
    if not app:
        raise HTTPException(status_code=404, detail="Application not found")
    
    return {
        "application_id": app["id"],
        "status": app["status"],
        "category": app["category"],
        "bonus_amount": app["bonus_amount"],
        "submitted_at": app["submitted_at"]
    }

@router.get("/stats")
async def get_whitelist_stats():
    """Get WhiteList statistics"""
    stats = {
        "total_applications": len(applications),
        "by_category": {},
        "by_status": {},
        "total_bonuses": 0
    }
    
    for app in applications:
        # Count by category
        category = app["category"]
        stats["by_category"][category] = stats["by_category"].get(category, 0) + 1
        
        # Count by status
        status = app["status"]
        stats["by_status"][status] = stats["by_status"].get(status, 0) + 1
        
        # Sum bonuses
        stats["total_bonuses"] += app["bonus_amount"]
    
    return stats

def get_category_bonus(category: str) -> int:
    """Get bonus amount for category"""
    bonuses = {
        "early_adopter": 500,
        "community": 300,
        "blockchain": 200,
        "streamer": 400
    }
    return bonuses.get(category, 0)

async def send_confirmation_email(email: str, name: str, application_id: str, category: str):
    """Send confirmation email (mock implementation)"""
    # In production, integrate with email service (SendGrid, Mailgun, etc.)
    logger.info(f"Sending confirmation email to {email} for application {application_id}")
    
    # Mock email content
    email_content = f"""
    Привет, {name}!
    
    Спасибо за интерес к RichGameiO! 🎮
    
    Ваша заявка на WhiteList принята:
    - ID заявки: {application_id}
    - Категория: {category}
    - Бонус: +{get_category_bonus(category)} RCOIN
    
    Мы рассмотрим вашу заявку в течение 48 часов и отправим уведомление.
    
    Следите за обновлениями:
    - Discord: discord.gg/richgameio
    - Telegram: @richgameio
    - Twitter: @RichGameiO
    
    С уважением,
    Команда RichGameiO 🚀
    """
    
    # TODO: Implement actual email sending
    print(f"EMAIL TO {email}:\n{email_content}")

# Admin routes (should be protected in production)
@router.get("/admin/applications")
async def get_all_applications():
    """Get all WhiteList applications (admin only)"""
    # TODO: Add admin authentication
    return {
        "applications": applications,
        "total": len(applications)
    }

@router.patch("/admin/applications/{application_id}")
async def update_application_status(application_id: str, status: str):
    """Update application status (admin only)"""
    # TODO: Add admin authentication
    
    valid_statuses = ["pending", "approved", "rejected"]
    if status not in valid_statuses:
        raise HTTPException(status_code=400, detail="Invalid status")
    
    app = next((app for app in applications if app["id"] == application_id), None)
    if not app:
        raise HTTPException(status_code=404, detail="Application not found")
    
    app["status"] = status
    app["updated_at"] = datetime.utcnow().isoformat()
    
    return {
        "success": True,
        "message": f"Application {application_id} status updated to {status}"
    }

