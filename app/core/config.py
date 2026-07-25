from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_env: str = "development"
    cors_origins: list[str] = ["http://localhost:3000"]

    # Service-to-service auth with fleazo-backend — scheme (shared secret header
    # vs signed JWT) not yet decided, see fleazo-ai/AGENTS.md.
    backend_base_url: str = "http://localhost:3001"
    backend_internal_api_key: str = ""

    # LLM provider not yet decided (OpenAI / Gemini / other) — see AGENTS.md.
    llm_api_key: str = ""


settings = Settings()
