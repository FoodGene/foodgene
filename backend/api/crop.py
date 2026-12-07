"""Crop yield prediction endpoint."""
from fastapi import APIRouter, HTTPException, status
from ml.models import crop_yield
from backend.schemas import CropYieldResponse

router = APIRouter(prefix="/crop-yield", tags=["crop"])


@router.get("", response_model=CropYieldResponse)
async def get_crop_yield(
    location: str,
    crop: str = "rice",
    soil_type: str = None,
    rainfall: float = None,
):
    """
    Get predicted crop yield for a location and crop type.

    Query parameters:
    - location: Geographic location (e.g., "Karnataka")
    - crop: Crop type (e.g., "rice", "wheat")
    - soil_type: Type of soil (optional)
    - rainfall: Annual rainfall in mm (optional)
    """
    try:
        features = {
            "location": location,
            "crop": crop,
        }
        if soil_type:
            features["soil_type"] = soil_type
        if rainfall:
            features["rainfall"] = rainfall

        result = crop_yield.predict(features)
        return CropYieldResponse(**result)

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Crop yield prediction failed: {str(e)}"
        )
