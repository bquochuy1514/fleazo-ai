from fastapi import APIRouter

router = APIRouter(prefix="/chatbot", tags=["chatbot"])

# TODO: AI shopping assistant — function-calling into fleazo-backend's plain
# product search (no recommendation engine). See fleazo-backend/AGENTS.md
# "AI Chatbot with Function Calling" for the example flow.
