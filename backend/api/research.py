"""Research summary endpoint."""
from fastapi import APIRouter, HTTPException, status
from ml.models import nlp
from backend.schemas import ResearchSummaryRequest, ResearchSummaryResponse

router = APIRouter(prefix="/research-summary", tags=["nlp"])


@router.post("", response_model=ResearchSummaryResponse)
async def summarize_research(request: ResearchSummaryRequest):
    """
    Summarize research text using NLP.

    - Extracts key sentences
    - Identifies highlights
    """
    try:
        result = nlp.summarize(request.text)
        return ResearchSummaryResponse(**result)

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Research summarization failed: {str(e)}"
        )
