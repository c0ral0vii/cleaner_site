from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parents[1]
load_dotenv(PROJECT_ROOT / ".env.dev")


def _admin_ids(raw_value: str) -> frozenset[int]:
    result: set[int] = set()
    for value in raw_value.split(","):
        value = value.strip()
        if value:
            result.add(int(value))
    return frozenset(result)


@dataclass(frozen=True, slots=True)
class Settings:
    database_url: str
    redis_url: str
    bot_token: str
    admin_ids: frozenset[int]
    internal_service_token: str
    public_base_url: str
    media_dir: Path
    frontend_dir: Path
    max_upload_bytes: int


def load_settings() -> Settings:
    media_dir = Path(os.getenv("MEDIA_DIR", "var/media"))
    if not media_dir.is_absolute():
        media_dir = PROJECT_ROOT / media_dir

    return Settings(
        database_url=os.getenv(
            "DATABASE_URL",
            "postgresql+asyncpg://cleaner:cleaner@localhost:5432/cleaner",
        ),
        redis_url=os.getenv("REDIS_URL", "redis://localhost:6379/0"),
        bot_token=os.getenv("BOT_TOKEN", "").strip(),
        admin_ids=_admin_ids(os.getenv("ADMIN_IDS", "")),
        internal_service_token=os.getenv("INTERNAL_SERVICE_TOKEN", "").strip(),
        public_base_url=os.getenv("PUBLIC_BASE_URL", "http://localhost:8000").rstrip(
            "/"
        ),
        media_dir=media_dir,
        frontend_dir=PROJECT_ROOT / "frontend",
        max_upload_bytes=int(
            os.getenv(
                "MAX_FILE_UPLOAD_MB",
                os.getenv("MAX_UPLOAD_MB", "100"),
            )
        )
        * 1024
        * 1024,
    )


settings = load_settings()
