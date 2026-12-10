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
    # Comma-separated extra keys, tried in order after gemini_api_key when a
    # call hits a 429 (free-tier quota exceeded) — see gemini_client.py's
    # fallback loop. Leave empty to keep single-key behavior.
    gemini_api_keys: str = ""
    # Pinned version instead of the "gemini-flash-latest" alias: the alias
    # tracks the newest flash model, which is also the most crowded one and
    # kept answering 503 "high demand" on the free tier.
    gemini_model: str = "gemini-3.5-flash"
    # Comma-separated models tried in order after gemini_model when a call
    # hits a 503 (model overloaded) — see gemini_client.py. Leave empty to
    # stay on gemini_model only.
    gemini_fallback_models: str = "gemini-3.5-flash-lite"

    @property
    def gemini_api_key_pool(self) -> list[str]:
        # gemini_api_key first (so existing single-key setups keep their
        # current key as the primary one), then gemini_api_keys in order,
        # deduped so a key listed in both spots isn't tried twice.
        keys = [self.gemini_api_key, *self.gemini_api_keys.split(",")]
        seen: set[str] = set()
        pool: list[str] = []
        for key in keys:
            key = key.strip()
            if key and key not in seen:
                seen.add(key)
                pool.append(key)
        return pool

    @property
    def gemini_model_chain(self) -> list[str]:
        # gemini_model first, then gemini_fallback_models in order, deduped
        models = [self.gemini_model, *self.gemini_fallback_models.split(",")]
        seen: set[str] = set()
        chain: list[str] = []
        for model in models:
            model = model.strip()
            if model and model not in seen:
                seen.add(model)
                chain.append(model)
        return chain


settings = Settings()
