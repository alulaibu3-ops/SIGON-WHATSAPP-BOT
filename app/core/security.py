import os
from pathlib import Path
from typing import Optional

from dotenv import load_dotenv


SENSITIVE_ENV_NAMES = (
    "WHATSAPP_ACCESS_TOKEN",
)


PROJECT_ROOT = Path(__file__).resolve().parents[2]
load_dotenv(PROJECT_ROOT / ".env", override=False)


def read_environment_value(name: str) -> Optional[str]:
    value = os.environ.get(name)
    if value is None:
        return None
    value = value.strip()
    return value or None


def redact_sensitive_text(text: str) -> str:
    redacted = text
    for name in SENSITIVE_ENV_NAMES:
        value = read_environment_value(name)
        if value:
            redacted = redacted.replace(value, "[REDACTED]")
    return redacted


def get_project_sessions_directory(project_root: Optional[Path] = None) -> Path:
    if project_root is None:
        project_root = Path(__file__).resolve().parents[2]
    sessions_directory = project_root / "sessions"
    sessions_directory.mkdir(parents=True, exist_ok=True)
    return sessions_directory