from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Central config. Values come from env vars or .env — nowhere else."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # Application
    app_name: str
    app_env: str
    debug: bool
    api_v1_prefix: str

    # Security
    secret_key: str
    access_token_expire_minutes: int
    algorithm: str

    # PostgreSQL
    database_url: str

    # Redis
    redis_url: str

    # Media storage — provider chosen via MEDIA_STORAGE_PROVIDER
    media_storage_provider: str = "cloudinary"

    # Cloudinary
    cloudinary_cloud_name: str
    cloudinary_api_key: str
    cloudinary_api_secret: str
    cloudinary_folder: str

    # Upload limits
    media_max_file_size_mb: int = 5

    # OpenAI
    openai_api_key: str
    openai_extraction_model: str
    openai_feature_model: str
    openai_explanation_model: str
    openai_embedding_model: str

    # Retrieval / ranking defaults
    resume_retrieval_top_k: int
    recommendation_top_n: int

    @property
    def is_development(self) -> bool:
        return self.app_env.lower() == "development"


@lru_cache
def get_settings() -> Settings:
    return Settings()
