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
    # "-latest" alias, not a pinned version — gemini-2.5-flash got cut off
    # from new API keys/projects ("no longer available to new users") even
    # though it still showed up in ListModels; the alias tracks whatever
    # Google currently considers the stable flash-tier model instead.
    gemini_model: str = "gemini-flash-latest"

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


settings = Settings()
