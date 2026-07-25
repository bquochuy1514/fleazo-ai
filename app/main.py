from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.routers import chatbot, listing_assistant, quality_score

app = FastAPI(title="Fleazo AI Service")

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(quality_score.router)
app.include_router(chatbot.router)
app.include_router(listing_assistant.router)


@app.get("/health")
def health():
    return {"status": "ok"}
