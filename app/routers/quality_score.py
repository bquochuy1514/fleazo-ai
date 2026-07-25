from fastapi import APIRouter

router = APIRouter(prefix="/quality-score", tags=["quality-score"])

# TODO: VN-CondScore — LLM + RAG condition-confidence scoring.
# Input: new listing (images + Vietnamese description) + retrieved reference
# listings from the same category with status SOLD/EXPIRED (see
# fleazo-backend/THESIS-NOVELTY.md). Output: score + missingInfo list.
# Blocked on thesis direction confirmation from GVHD.
