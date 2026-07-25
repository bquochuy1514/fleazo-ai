from fastapi import APIRouter

router = APIRouter(prefix="/listing-assistant", tags=["listing-assistant"])

# TODO: AI Listing Assistant — multimodal LLM call, input = uploaded images +
# the seller's existing leaf category list (must be passed in, never let the
# model invent category names — match the result back to a real categoryId).
# Output: suggested title, description, categoryId, condition. Seller-confirm
# only, never auto-fills and submits on its own.
