from pydantic import BaseSettings

class Settings(BaseSettings):
    BOT_TOKEN: str = "8578726284:AAE6M4tWHImH5tNcWlN-idx76bb-xMMAeTk"
    MP_ACCESS_TOKEN: str = ""
    MP_WEBHOOK_SECRET: str = ""
    SMS_ACTIVATE_KEY: str = "292425ce2e6eebdc539b54872AA6ec52"
    SMS_ACTIVATE_API: str = "https://api.sms-activate.ae/stubs/handler_api.php"
    DATABASE_URL: str = "postgresql+asyncpg://postgres:postgres@db:5432/smsbotdb"
    BASE_URL: str = "http://localhost:8000"
    MARKUP: float = 1.10
    PAYMENT_WEBHOOK_SECRET: str = ""

    class Config:
        env_file = "../../.env"

settings = Settings()
