"""Food request and diet plan endpoint."""
import uuid
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from backend.db import get_db
from backend.schemas import FoodRequestInput, FoodRequestResponse, DietPlan
from backend.core.auth import get_current_user
from backend.core.models import FoodRequest, Profile
from ml.models import diet_generator

router = APIRouter(prefix="/food-request", tags=["diet"])


@router.post("", response_model=FoodRequestResponse)
async def generate_diet_plan(
    request: FoodRequestInput,
    current_user: str = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Generate a personalized diet plan.

    - Accepts user goals (weight_loss, weight_gain, maintenance)
    - Considers allergies and constraints
    - Returns day's meal plan with calories
    """
    request_id = str(uuid.uuid4())

    # Get user's profile for context
    profile = db.query(Profile).filter(Profile.user_id == current_user).first()
    if not profile:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Please complete profile first"
        )

    # Prepare constraints
    constraints = request.constraints or {}
    constraints["goal"] = request.goal
    constraints["allergies"] = request.allergies or []
    constraints["preferred_cuisines"] = request.preferred_cuisines or ["indian"]

    # Default calorie targets based on goal
    if "calories_per_day" not in constraints:
        if request.goal == "weight_loss":
            constraints["calories_per_day"] = 1500
        elif request.goal == "weight_gain":
            constraints["calories_per_day"] = 2500
        else:
            constraints["calories_per_day"] = 2000

    # Generate plan using ML model
    try:
        food_items = [
            {"label": "chicken", "confidence": 0.9},
            {"label": "rice", "confidence": 0.85},
            {"label": "broccoli", "confidence": 0.8},
        ]

        plan_data = diet_generator.generate(
            profile=profile.__dict__,
            food_items=food_items,
            constraints=constraints
        )

        plan = DietPlan(**plan_data)

        # Store request
        food_req = FoodRequest(
            id=request_id,
            user_id=current_user,
            goal=request.goal,
            allergies=request.allergies,
            constraints=constraints,
            preferred_cuisines=request.preferred_cuisines,
            generated_plan=plan.dict(),
            accepted=False,
        )
        db.add(food_req)
        db.commit()

        return FoodRequestResponse(
            request_id=request_id,
            plan=plan,
            accepted=False,
        )

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Diet plan generation failed: {str(e)}"
        )


@router.post("/{request_id}/accept")
async def accept_diet_plan(
    request_id: str,
    current_user: str = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Accept a generated diet plan (award points).
    """
    food_req = db.query(FoodRequest).filter(
        FoodRequest.id == request_id,
        FoodRequest.user_id == current_user
    ).first()

    if not food_req:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Request not found"
        )

    food_req.accepted = True

    # Award points
    profile = db.query(Profile).filter(Profile.user_id == current_user).first()
    if profile:
        profile.gamification_points += 50
        db.commit()

    return {"request_id": request_id, "accepted": True, "points_awarded": 50}
