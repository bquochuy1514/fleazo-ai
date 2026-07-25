from fastapi import APIRouter, Depends, File, HTTPException, UploadFile

from app.core.security import verify_internal_api_key
from app.schemas.listing_assistant import ListingSuggestion
from app.services.listing_assistant_service import suggest_listing

router = APIRouter(
    prefix="/listing-assistant",
    tags=["listing-assistant"],
    dependencies=[Depends(verify_internal_api_key)],
)


@router.post("/suggest", response_model=ListingSuggestion)
async def suggest(images: list[UploadFile] = File(...)):
    try:
        return await suggest_listing(images)
    except Exception as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc
