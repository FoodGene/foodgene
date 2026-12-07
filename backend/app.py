"""Main FastAPI application."""
from pathlib import Path

from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parents[1] / ".env")

import os
import logging
import secrets
import uuid
from datetime import datetime
from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from datetime import timedelta
from pydantic import BaseModel
from typing import Optional, List, Dict, Any

from backend.db import init_db
from backend.core.auth import (
    create_access_token,
    hash_password,
    verify_dev_user,
    verify_password,
    ACCESS_TOKEN_EXPIRE_MINUTES,
)
from backend.schemas import LoginRequest, TokenResponse, FeaturesResponse
import json

# Try to import ml.llm module
try:
    from ml.llm import call_llm_for_plan, call_llm_for_single_meal
except ImportError:
    call_llm_for_plan = None
    call_llm_for_single_meal = None

# Try to import sendgrid
try:
    from sendgrid import SendGridAPIClient
    from sendgrid.helpers.mail import Mail
except ImportError:
    SendGridAPIClient = None
    Mail = None

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# ===== Pydantic Models for new endpoints =====
class MacroTarget(BaseModel):
    protein_g: int
    fat_g: int
    carbs_g: int

class DietProfile(BaseModel):
    diet_pref: str
    allergies: Optional[List[str]] = []

class GeneratePlanRequest(BaseModel):
    calories: int
    macros: MacroTarget
    profile: DietProfile

class SwapMealRequest(BaseModel):
    plan_id: str
    day: str
    meal_index: int
    profile: DietProfile

class EmailPlanRequest(BaseModel):
    email: str
    plan_id: str

class QuestionnaireRequest(BaseModel):
    email: str
    height: str
    weight: str
    age: str
    gender: str
    mealType: str
    activityLevel: str
    goal: str
    weeklyEating: List[str]
    allergies: str
    existingConditions: str
    dietType: str

class SignupRequest(BaseModel):
    email: str
    password: str

class QuestionnaireResponse(BaseModel):
    user_id: str
    access_token: str
    user_email: str
    profile: Dict[str, Any]

# ===== In-memory storage for plans and users =====
PLANS: Dict[str, Dict[str, Any]] = {}
USERS: Dict[str, Dict[str, Any]] = {}  # email -> {password_hash, profile, created_at}


# ===== Helper functions =====
def normalize_grocery_item(item: str) -> str:
    """Normalize grocery item name: lowercase, strip, remove trailing 's' for simple plurals."""
    item = item.lower().strip()
    # Remove trailing 's' if it looks like a plural (simple heuristic)
    if item.endswith('s') and len(item) > 2:
        # Avoid removing 's' from words like 'rice', 'glass', etc.
        if not item.endswith(('ss', 'us')):
            item = item[:-1]
    return item


def categorize_grocery_items(raw_list: List[Dict[str, str]]) -> List[Dict[str, Any]]:
    """
    Post-process and categorize grocery list from LLM.

    Returns list of dicts: [{"category": "...", "items": [{"name": "...", "quantity": "..."}]}]
    """
    category_map = {
        "oats": "grains", "rice": "grains", "wheat": "grains", "bread": "grains", "pasta": "grains",
        "chicken": "protein", "beef": "protein", "fish": "protein", "egg": "protein", "tofu": "protein", "bean": "protein",
        "spinach": "vegetables", "carrot": "vegetables", "broccoli": "vegetables", "tomato": "vegetables", "potato": "vegetables", "onion": "vegetables",
        "milk": "dairy", "yogurt": "dairy", "cheese": "dairy", "butter": "dairy",
        "apple": "fruits", "banana": "fruits", "orange": "fruits", "berry": "fruits", "grape": "fruits",
        "oil": "oils", "olive": "oils",
    }

    # Normalize items and group by category
    items_by_category: Dict[str, List[Dict[str, str]]] = {}

    for item_entry in raw_list:
        item_name = normalize_grocery_item(item_entry.get("item", ""))
        quantity = item_entry.get("quantity", "").strip()

        if not item_name:
            continue

        # Find category
        category = "other"
        for key, cat in category_map.items():
            if key in item_name:
                category = cat
                break

        if category not in items_by_category:
            items_by_category[category] = []

        items_by_category[category].append({"name": item_name, "quantity": quantity})

    # Convert to output format
    result = []
    for category in sorted(items_by_category.keys()):
        result.append({
            "category": category,
            "items": items_by_category[category]
        })

    return result


def render_plan_html(plan: Dict[str, Any]) -> str:
    """Render a meal plan as simple HTML for email and PDF."""
    html = """
    <html>
    <head>
        <style>
            body { font-family: Arial, sans-serif; color: #333; }
            h1 { color: #0284c7; }
            h2 { color: #0284c7; margin-top: 20px; }
            table { width: 100%; border-collapse: collapse; margin: 10px 0; }
            th, td { border: 1px solid #ddd; padding: 8px; text-align: left; }
            th { background-color: #f0f0f0; }
            .meal-item { margin: 8px 0; padding: 8px; background: #f9f9f9; border-radius: 4px; }
            .grocery-section { margin: 20px 0; }
            .grocery-category { margin: 10px 0; }
            .grocery-category h3 { margin: 8px 0 4px 0; }
            ul { margin: 4px 0; padding-left: 20px; }
        </style>
    </head>
    <body>
        <h1>Your Personalized 7-Day Meal Plan</h1>
    """

    # Plan days and meals
    if "days" in plan:
        for day_info in plan["days"]:
            html += f"<h2>{day_info.get('day', 'Day')}</h2>"
            for meal in day_info.get("meals", []):
                html += f"""<div class="meal-item">
                    <strong>{meal.get('name', 'Meal')}</strong> - {meal.get('serving', '')} |
                    {meal.get('cal', 0)} cal | P: {meal.get('protein_g', 0)}g | C: {meal.get('carbs_g', 0)}g | F: {meal.get('fat_g', 0)}g
                </div>"""

    # Grocery list
    if "grocery_list" in plan:
        html += '<div class="grocery-section"><h2>Grocery List</h2>'
        if isinstance(plan["grocery_list"], list) and len(plan["grocery_list"]) > 0:
            if "category" in plan["grocery_list"][0]:
                # Categorized format
                for cat_group in plan["grocery_list"]:
                    html += f'<div class="grocery-category"><h3>{cat_group.get("category", "Other")}</h3><ul>'
                    for item in cat_group.get("items", []):
                        html += f'<li>{item.get("name", "Item")} - {item.get("quantity", "")}</li>'
                    html += '</ul></div>'
            else:
                # Simple format
                html += '<ul>'
                for item in plan["grocery_list"]:
                    html += f'<li>{item.get("item", item.get("name", "Item"))} - {item.get("quantity", "")}</li>'
                html += '</ul>'
        html += '</div>'

    html += """
    </body>
    </html>
    """
    return html

# Initialize FastAPI app
app = FastAPI(
    title="FoodGene API",
    description="AI-powered nutrition and agriculture service",
    version="1.0.0",
    docs_url="/docs",
    openapi_url="/openapi.json",
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        origin.strip()
        for origin in os.getenv(
            "CORS_ORIGINS",
            "http://localhost:5173,http://127.0.0.1:5173",
        ).split(",")
        if origin.strip()
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Initialize database
@app.on_event("startup")
async def startup():
    """Initialize database on startup."""
    init_db()
    logger.info("Database initialized")


# Health check
@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "ok"}


# ===== New Meal Planning Endpoints =====
@app.post("/api/generate-plan")
async def generate_plan(request: GeneratePlanRequest):
    """Generate a 7-day personalized meal plan using OpenAI."""
    if call_llm_for_plan is None:
        raise HTTPException(status_code=500, detail="OpenAI module not available")

    try:
        plan = call_llm_for_plan(
            calories=request.calories,
            macros=request.macros.dict(),
            profile=request.profile.dict()
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=f"Plan generation failed: {str(e)}")
    except Exception as e:
        logger.exception("Unexpected error in generate_plan")
        raise HTTPException(status_code=500, detail="Internal server error")

    # Post-process grocery list: normalize and categorize
    if "grocery_list" in plan:
        plan["grocery_list"] = categorize_grocery_items(plan["grocery_list"])

    # Store in memory
    plan_id = str(uuid.uuid4())
    PLANS[plan_id] = {
        "plan": plan,
        "created_at": datetime.now().isoformat()
    }

    return {
        "plan_id": plan_id,
        "plan": plan
    }


@app.post("/api/swap-meal")
async def swap_meal(request: SwapMealRequest):
    """Replace a single meal in an existing plan."""
    if call_llm_for_single_meal is None:
        raise HTTPException(status_code=500, detail="OpenAI module not available")

    # Validate plan exists
    if request.plan_id not in PLANS:
        raise HTTPException(status_code=404, detail="Plan not found")

    stored = PLANS[request.plan_id]
    plan = stored["plan"]

    # Validate day and meal index
    day_found = False
    for day_info in plan.get("days", []):
        if day_info.get("day") == request.day:
            day_found = True
            if request.meal_index >= len(day_info.get("meals", [])):
                raise HTTPException(status_code=400, detail="Meal index out of range")
            break

    if not day_found:
        raise HTTPException(status_code=400, detail="Day not found in plan")

    # Call LLM to generate replacement meal
    # (Using a dummy calories/macros; in production, would extract from profile or request)
    try:
        new_meal = call_llm_for_single_meal(
            plan_json=plan,
            day=request.day,
            meal_index=request.meal_index,
            calories=2000,  # Default; could be parameterized
            macros={"protein_g": 150, "fat_g": 65, "carbs_g": 250},
            profile=request.profile.dict()
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=f"Meal swap failed: {str(e)}")
    except Exception as e:
        logger.exception("Unexpected error in swap_meal")
        raise HTTPException(status_code=500, detail="Internal server error")

    # Update plan in memory
    for day_info in plan.get("days", []):
        if day_info.get("day") == request.day:
            day_info["meals"][request.meal_index] = new_meal
            break

    return {
        "new_meal": new_meal,
        "plan": plan
    }


@app.post("/api/email-plan")
async def email_plan(request: EmailPlanRequest):
    """Email a meal plan to a user."""
    if SendGridAPIClient is None:
        raise HTTPException(status_code=500, detail="SendGrid module not available")

    # Validate plan exists
    if request.plan_id not in PLANS:
        raise HTTPException(status_code=404, detail="Plan not found")

    plan = PLANS[request.plan_id]["plan"]

    # Render HTML
    html_content = render_plan_html(plan)

    # Send email
    sendgrid_key = os.getenv("SENDGRID_KEY")
    if not sendgrid_key:
        raise HTTPException(status_code=500, detail="SENDGRID_KEY not configured")

    try:
        sg = SendGridAPIClient(sendgrid_key)
        message = Mail(
            from_email="noreply@foodgene.local",
            to_emails=request.email,
            subject="Your Personalized 7-Day Meal Plan from FoodGene",
            html_content=html_content
        )
        response = sg.send(message)
        if response.status_code < 300:
            return {"status": "sent"}
        else:
            logger.error(f"SendGrid API returned status {response.status_code}")
            raise HTTPException(status_code=500, detail="Failed to send email")
    except Exception as e:
        logger.exception(f"Email send failed: {e}")
        raise HTTPException(status_code=500, detail="Failed to send email")


# ===== Original endpoints (unchanged) =====


# ===== Authentication Endpoints =====

@app.post("/api/auth/login")
async def login_user(request: SignupRequest):
    """Login with email and password."""
    if request.email not in USERS:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password"
        )

    user = USERS[request.email]
    if not verify_password(request.password, user["password_hash"]):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password"
        )

    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": request.email},
        expires_delta=access_token_expires
    )

    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user_email": request.email
    }


@app.post("/api/auth/signup")
async def signup_user(request: SignupRequest):
    """Create a new user account."""
    # Validate email format
    if not request.email or '@' not in request.email:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid email format"
        )

    if request.email in USERS:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )

    if len(request.password) < 6:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Password must be at least 6 characters"
        )

    # Create user
    password_hash = hash_password(request.password)
    USERS[request.email] = {
        "password_hash": password_hash,
        "profile": {},
        "created_at": datetime.now().isoformat()
    }

    # Generate token
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": request.email},
        expires_delta=access_token_expires
    )

    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user_email": request.email
    }


@app.post("/api/questionnaire/submit", response_model=QuestionnaireResponse)
async def submit_questionnaire(request: QuestionnaireRequest):
    """Save user questionnaire and profile data."""
    user_email = request.email

    if not user_email:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User email not provided"
        )

    # Store questionnaire data
    profile_data = {
        "height": request.height,
        "weight": request.weight,
        "age": request.age,
        "gender": request.gender,
        "mealType": request.mealType,
        "activityLevel": request.activityLevel,
        "goal": request.goal,
        "weeklyEating": request.weeklyEating,
        "allergies": request.allergies,
        "existingConditions": request.existingConditions,
        "dietType": request.dietType,
        "updated_at": datetime.now().isoformat()
    }

    if user_email in USERS:
        USERS[user_email]["profile"] = profile_data
    else:
        # Create user if doesn't exist (for demo purposes)
        USERS[user_email] = {
            "password_hash": hash_password(secrets.token_urlsafe(32)),
            "profile": profile_data,
            "created_at": datetime.now().isoformat()
        }

    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user_email},
        expires_delta=access_token_expires
    )

    return QuestionnaireResponse(
        user_id=user_email,
        access_token=access_token,
        user_email=user_email,
        profile=profile_data
    )


@app.get("/api/user/profile")
async def get_user_profile(email: str = None):
    """Get user profile data."""
    if not email:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email parameter required"
        )

    if email not in USERS:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )

    user = USERS[email]
    return {
        "email": email,
        "profile": user.get("profile", {}),
        "created_at": user.get("created_at")
    }


# Original authentication (for backward compatibility)
@app.post("/auth/login", response_model=TokenResponse)
async def login_dev(request: LoginRequest):
    """
    Generate JWT token with username and password.

    This legacy endpoint is disabled unless development credentials are configured.
    """
    if not os.getenv("DEV_LOGIN_USERNAME") or not os.getenv("DEV_LOGIN_PASSWORD"):
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Development login is not configured"
        )

    user_id = verify_dev_user(request.username, request.password)
    if not user_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials"
        )

    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user_id},
        expires_delta=access_token_expires
    )

    return TokenResponse(access_token=access_token)


# API routes
# (Original feature routes could be added here if needed)
# app.include_router(scan.router, prefix="/api/v1")
# app.include_router(profile.router, prefix="/api/v1")
# etc.


# ===== Profile Endpoints (API v1) =====
@app.post("/api/v1/profile")
async def create_or_update_profile(profile_data: dict):
    """Create or update user profile."""
    email = profile_data.get("email") or profile_data.get("userId")
    if not email:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email or userId required"
        )

    if email in USERS:
        USERS[email]["profile"].update(profile_data)
    else:
        USERS[email] = {
            "password_hash": hash_password(secrets.token_urlsafe(32)),
            "profile": profile_data,
            "created_at": datetime.now().isoformat()
        }

    return {
        "id": email,
        "email": email,
        "profile": USERS[email]["profile"],
        "created_at": USERS[email].get("created_at")
    }


@app.get("/api/v1/profile/{user_id}")
async def get_profile(user_id: str):
    """Get user profile by ID or email."""
    if user_id not in USERS:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Profile not found"
        )

    user = USERS[user_id]
    return {
        "id": user_id,
        "email": user_id,
        "profile": user.get("profile", {}),
        "created_at": user.get("created_at")
    }


# ===== Food Request Endpoints (API v1) =====
@app.post("/api/v1/food-request")
async def create_food_request(request: dict):
    """Create a food/meal plan request."""
    request_id = str(uuid.uuid4())

    food_request = {
        "id": request_id,
        "created_at": datetime.now().isoformat(),
        "status": "pending",
        **request
    }

    # Store request (in a real app, this would go to a database)
    # For now, we'll just return success
    return {
        "id": request_id,
        "status": "created",
        "data": food_request
    }


@app.get("/api/v1/food-request/{request_id}")
async def get_food_request(request_id: str):
    """Get a food request by ID."""
    # In a real app, would fetch from database
    # For now, return a mock response
    return {
        "id": request_id,
        "status": "pending",
        "created_at": datetime.now().isoformat()
    }


@app.post("/api/v1/food-request/{request_id}/accept")
async def accept_food_request(request_id: str):
    """Accept a food request."""
    return {
        "id": request_id,
        "status": "accepted",
        "updated_at": datetime.now().isoformat()
    }


# ===== Scan Endpoints (API v1) =====
@app.post("/api/v1/scan")
async def upload_scan(scan_data: dict):
    """Upload food scan data."""
    scan_id = str(uuid.uuid4())
    return {
        "id": scan_id,
        "status": "processed",
        "created_at": datetime.now().isoformat(),
        "data": scan_data
    }


# ===== Crop Yield Endpoints (API v1) =====
@app.get("/api/v1/crop-yield")
async def predict_crop_yield(location: str = None, crop_type: str = None):
    """Predict crop yield."""
    return {
        "location": location,
        "crop_type": crop_type,
        "predicted_yield": 5000,  # Mock data
        "confidence": 0.85
    }


# ===== Research Summary Endpoints (API v1) =====
@app.post("/api/v1/research-summary")
async def generate_research_summary(request: dict):
    """Generate research summary from text."""
    return {
        "id": str(uuid.uuid4()),
        "summary": "Research summary generated",
        "key_findings": [],
        "created_at": datetime.now().isoformat()
    }


# Features endpoint
@app.get("/api/v1/features", response_model=FeaturesResponse)
async def get_features():
    """Get list of enabled features."""
    return FeaturesResponse(
        title="FoodGene Features",
        description="AI-powered nutrition and agriculture service",
        features=[
            {
                "name": "Food Scanner",
                "description": "Upload images or provide food data to get nutritional analysis",
                "endpoint": "POST /api/v1/scan",
            },
            {
                "name": "Profile Management",
                "description": "Create and manage user profiles with health and preference data",
                "endpoint": "POST /api/v1/profile",
            },
            {
                "name": "Diet Planning",
                "description": "Generate personalized diet plans based on goals and constraints",
                "endpoint": "POST /api/v1/food-request",
            },
            {
                "name": "Crop Yield Prediction",
                "description": "Predict agricultural yield based on location and conditions",
                "endpoint": "GET /api/v1/crop-yield",
            },
            {
                "name": "Research Summarization",
                "description": "Summarize research text and extract key findings",
                "endpoint": "POST /api/v1/research-summary",
            },
        ]
    )


# Global error handler
@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    """Handle unexpected errors."""
    logger.error(f"Unhandled error: {exc}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error"}
    )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "backend.app:app",
        host="127.0.0.1",
        port=8000,
        reload=os.getenv("ENV") != "production"
    )
