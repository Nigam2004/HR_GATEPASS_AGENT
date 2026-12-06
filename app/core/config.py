import os
from pydantic_settings import BaseSettings, SettingsConfigDict
from pathlib import Path
from dotenv import load_dotenv
# Project root: hr_gatepass_agent/
BASE_DIR = Path(__file__).resolve().parents[2]
UPLOAD_DIR = BASE_DIR / "uploads"
DATABASE_PATH = BASE_DIR / "checkpoints.sqlite"
load_dotenv(BASE_DIR / ".env")
SARVAM_API_KEY=os.getenv("SARVAM_API_KEY")
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10 MB
EXPECTED_PDF_COUNT = 5
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)



class Settings(BaseSettings):

    MONGO_URI: str
    MONGO_DB_NAME: str = "hr_gatepass"

    SECRET_KEY: str
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60

    model_config = SettingsConfigDict(
        env_file=".env",
        extra="ignore"
    )


settings = Settings()

