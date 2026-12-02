"""Configurações centrais da OX IA, sem autenticação e sem banco SQL."""
import os
from pathlib import Path
BASE_DIR = Path(__file__).resolve().parent
STATIC_DIR = BASE_DIR
KNOWLEDGE_FILE = Path(os.getenv("OX_KNOWLEDGE_FILE", str(BASE_DIR / "conhecimento.json")))
LLM_BASE_URL = os.getenv("OX_LLM_BASE_URL", "").strip()
LLM_MODEL = os.getenv("OX_LLM_MODEL", "").strip()
LLM_API_KEY = os.getenv("OX_LLM_API_KEY", "").strip()
LLM_TIMEOUT = int(os.getenv("OX_LLM_TIMEOUT", "25"))
MAX_MESSAGE_CHARS = 4000
HISTORY_LIMIT = 8
HISTORY_MAX_CHARS = 12000
ENABLE_DOCS = os.getenv("OX_ENABLE_DOCS", "false").lower() in ("1", "true", "yes")
IS_PRODUCTION = os.getenv("OX_ENV", "development").lower() == "production"
