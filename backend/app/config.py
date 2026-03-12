from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # OpenAI
    openai_api_key: str

    # Supabase
    supabase_url: str
    supabase_key: str

    # YouTube / Google
    youtube_api_key: str
    google_api_key: str

    # Pexels
    pexels_api_key: str

    # News + Exchange
    news_api_key: str
    exchange_api_key: str

    # JWT
    secret_key: str
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 1440  # 24 hours

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


settings = Settings()
