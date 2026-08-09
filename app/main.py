from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.openapi.utils import get_openapi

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


def _mark_binary_fields_for_swagger_ui(schema: dict) -> None:
    # FastAPI emits OpenAPI 3.1's `contentMediaType` for file upload fields,
    # but the bundled Swagger UI only recognizes the older OpenAPI 3.0
    # `format: binary` marker to render a file-picker widget — without this,
    # upload fields show up as plain text/string inputs in /docs.
    for schema_def in schema.get("components", {}).get("schemas", {}).values():
        for prop in schema_def.get("properties", {}).values():
            target = prop.get("items", prop)
            if target.get("contentMediaType"):
                target.pop("contentMediaType", None)
                target["format"] = "binary"


def custom_openapi():
    if app.openapi_schema:
        return app.openapi_schema
    schema = get_openapi(title=app.title, version=app.version, routes=app.routes)
    _mark_binary_fields_for_swagger_ui(schema)
    app.openapi_schema = schema
    return app.openapi_schema


app.openapi = custom_openapi


# methods=["GET", "HEAD"] — unlike Express (fleazo-backend), Starlette
# doesn't auto-add HEAD support to a GET route, and uptime pingers
# (UptimeRobot included) default to HEAD requests to keep checks cheap.
@app.api_route("/health", methods=["GET", "HEAD"])
def health():
    return {"status": "ok"}
