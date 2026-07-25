from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_env: str = "development"
    cors_origins: list[str] = ["http://localhost:3000"]

    # Service-to-service auth with fleazo-backend — scheme (shared secret header
    # vs signed JWT) not yet decided, see fleazo-ai/AGENTS.md.
    backend_base_url: str = "http://localhost:8080"
    backend_internal_api_key: str = ""

    gemini_api_key: str = ""
    # "-latest" alias, not a pinned version — gemini-2.5-flash got cut off
    # from new API keys/projects ("no longer available to new users") even
    # though it still showed up in ListModels; the alias tracks whatever
    # Google currently considers the stable flash-tier model instead.
    gemini_model: str = "gemini-flash-latest"


settings = Settings()
