"""Pydantic schemas for request/response validation."""
from datetime import datetime
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, EmailStr, Field


class ScannerUploadRequest(BaseModel):
    """Request schema for POST /api/v1/scan."""
    uploader_id: str
    timestamp: datetime
    image_base64: Optional[str] = None
    file_path: Optional[str] = None


class NutritionInfo(BaseModel):
    """Nutrition information for a food item."""
    cal: float
    protein: float
    carbs: float
    fat: float


class DetectedItem(BaseModel):
    """Detected food item from scanner."""
    label: str
    confidence: float
    nutrition: NutritionInfo


class ScannerUploadResponse(BaseModel):
    """Response schema for POST /api/v1/scan."""
    scan_id: str
    items: List[DetectedItem]
    points_awarded: int


class ProfileRequest(BaseModel):
    """Request schema for POST /api/v1/profile."""
    user_id: str
    name: str
    age: Optional[int] = None
    weight: Optional[float] = None
    height: Optional[float] = None
    activity_level: Optional[str] = None
    dietary_preferences: Optional[Dict[str, Any]] = None
    allergies: Optional[List[str]] = None
    medical_conditions: Optional[List[str]] = None
    goals: Optional[str] = None


class ProfileResponse(BaseModel):
    """Response schema for POST /api/v1/profile."""
    user_id: str
    profile_id: str
    name: str
    profile_complete: bool
    gamification_points: int
    level: int


class MealItem(BaseModel):
    """Item in a meal."""
    name: str
    qty: str
    cal: float
    protein: Optional[float] = None
    carbs: Optional[float] = None
    fat: Optional[float] = None


class Meal(BaseModel):
    """Single meal in a diet plan."""
    name: str
    items: List[MealItem]
    cal_total: float


class DietPlan(BaseModel):
    """Generated diet plan."""
    summary: str
    meals: List[Meal]
    daily_calories: float
    daily_protein: Optional[float] = None
    daily_carbs: Optional[float] = None
    daily_fat: Optional[float] = None


class FoodRequestInput(BaseModel):
    """Request schema for POST /api/v1/food-request."""
    user_id: str
    goal: str  # weight_loss, weight_gain, maintenance
    allergies: Optional[List[str]] = None
    constraints: Optional[Dict[str, Any]] = None
    preferred_cuisines: Optional[List[str]] = None


class FoodRequestResponse(BaseModel):
    """Response schema for POST /api/v1/food-request."""
    request_id: str
    plan: DietPlan
    accepted: bool


class CropYieldRequest(BaseModel):
    """Request schema for GET /api/v1/crop-yield."""
    location: str
    crop: str
    soil_type: Optional[str] = None
    rainfall: Optional[float] = None


class CropYieldResponse(BaseModel):
    """Response schema for GET /api/v1/crop-yield."""
    yield_estimate: float
    unit: str = "kg/ha"
    confidence: float


class ResearchSummaryRequest(BaseModel):
    """Request schema for POST /api/v1/research-summary."""
    text: str = Field(..., min_length=10)


class ResearchSummaryResponse(BaseModel):
    """Response schema for POST /api/v1/research-summary."""
    summary: str
    highlights: List[str]


class FeaturesResponse(BaseModel):
    """Response schema for GET /api/v1/features."""
    title: str
    description: str
    features: List[Dict[str, Any]]


class TokenResponse(BaseModel):
    """JWT token response."""
    access_token: str
    token_type: str = "bearer"


class LoginRequest(BaseModel):
    """Login request with username and password."""
    username: str
    password: str
