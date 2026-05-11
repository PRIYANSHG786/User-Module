import os
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    PROJECT_NAME: str = "FastAPI User Module"
    SECRET_KEY: str = (
        "cdcd587aa4eaa0dbfacb8c1bead2fa15360e6234fc2738d9b3614f43b3eb7c27"  # replace with your actual key
    )
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30

    DATABASE_URL: str = os.getenv(
        "DATABASE_URL", "postgresql://postgres:9664094392@localhost:5432/fast_rootdb"
    )

    class Config:
        env_file = ".env"


settings = Settings()
