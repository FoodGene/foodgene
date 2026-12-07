"""Scanner upload endpoint."""
import uuid
from fastapi import APIRouter, Depends, File, UploadFile, HTTPException, status, Form
from sqlalchemy.orm import Session
import base64

from backend.db import get_db
from backend.schemas import ScannerUploadRequest, ScannerUploadResponse, DetectedItem, NutritionInfo
from backend.core.auth import get_current_user
from backend.core.models import Scan, Profile
from ml.models import food_scanner

router = APIRouter(prefix="/scan", tags=["scanner"])


@router.post("", response_model=ScannerUploadResponse)
async def upload_scan(
    current_user: str = Depends(get_current_user),
    db: Session = Depends(get_db),
    file: UploadFile = File(None),
    image_base64: str = Form(None),
):
    """
    Upload an image or base64 for food scanning.

    - Accepts multipart/form-data with file or base64-encoded image
    - Returns detected food items with confidence scores
    - Awards gamification points
    """
    scan_id = str(uuid.uuid4())

    try:
        # Get image data
        image_data = None
        if file:
            image_data = await file.read()
        elif image_base64:
            image_data = base64.b64decode(image_base64)
        else:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Either file or image_base64 required"
            )

        # Call ML model
        detected_items = food_scanner.predict(image_data or image_base64 or {})

        # Map to response schema
        items = [
            DetectedItem(
                label=item["label"],
                confidence=item["confidence"],
                nutrition=NutritionInfo(**item["nutrition"])
            )
            for item in detected_items
        ]

        # Award points
        points_awarded = 10

        # Update user's gamification score
        profile = db.query(Profile).filter(Profile.user_id == current_user).first()
        if profile:
            profile.gamification_points += points_awarded
            db.commit()

        # Store scan in database
        scan = Scan(
            id=scan_id,
            user_id=current_user,
            detected_items=[item.dict() for item in items],
            confidence_scores=[item.confidence for item in items],
            points_awarded=points_awarded
        )
        db.add(scan)
        db.commit()

        return ScannerUploadResponse(
            scan_id=scan_id,
            items=items,
            points_awarded=points_awarded
        )

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Scan processing failed: {str(e)}"
        )
