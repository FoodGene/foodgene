"""Profile management endpoint."""
import uuid
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from backend.db import get_db
from backend.schemas import ProfileRequest, ProfileResponse
from backend.core.auth import get_current_user
from backend.core.models import Profile, Gamification

router = APIRouter(prefix="/profile", tags=["profile"])


@router.post("", response_model=ProfileResponse)
async def create_or_update_profile(
    request: ProfileRequest,
    current_user: str = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Create or update user profile.

    - Validates input with Pydantic
    - Updates gamification points for profile completion
    """
    # Check if profile exists
    profile = db.query(Profile).filter(Profile.user_id == current_user).first()

    if not profile:
        profile_id = str(uuid.uuid4())
        profile = Profile(
            id=profile_id,
            user_id=current_user,
            name=request.name,
            age=request.age,
            weight=request.weight,
            height=request.height,
            activity_level=request.activity_level,
            dietary_preferences=request.dietary_preferences,
            allergies=request.allergies,
            medical_conditions=request.medical_conditions,
            goals=request.goals,
            profile_complete=True,
            gamification_points=25,  # Points for creating profile
            level=1,
        )
        db.add(profile)

        # Create gamification record
        gamif = Gamification(
            id=str(uuid.uuid4()),
            user_id=current_user,
            total_points=25,
            level=1,
        )
        db.add(gamif)
    else:
        # Update existing
        profile.name = request.name
        profile.age = request.age
        profile.weight = request.weight
        profile.height = request.height
        profile.activity_level = request.activity_level
        profile.dietary_preferences = request.dietary_preferences
        profile.allergies = request.allergies
        profile.medical_conditions = request.medical_conditions
        profile.goals = request.goals
        profile.profile_complete = True

        # Award points for update if not already maxed
        if profile.gamification_points < 50:
            points_delta = 5
            profile.gamification_points += points_delta

            # Update gamification record
            gamif = db.query(Gamification).filter(
                Gamification.user_id == current_user
            ).first()
            if gamif:
                gamif.total_points += points_delta

    db.commit()
    db.refresh(profile)

    return ProfileResponse(
        user_id=profile.user_id,
        profile_id=profile.id,
        name=profile.name,
        profile_complete=profile.profile_complete,
        gamification_points=profile.gamification_points,
        level=profile.level,
    )


@router.get("/{user_id}", response_model=ProfileResponse)
async def get_profile(
    user_id: str,
    current_user: str = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Get user profile."""
    if user_id != current_user:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Cannot access other users' profiles"
        )

    profile = db.query(Profile).filter(Profile.user_id == current_user).first()
    if not profile:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Profile not found"
        )

    return ProfileResponse(
        user_id=profile.user_id,
        profile_id=profile.id,
        name=profile.name,
        profile_complete=profile.profile_complete,
        gamification_points=profile.gamification_points,
        level=profile.level,
    )
