"""
Configuration: Logger, API clients, and settings.

This module is imported by everything else, so it must have zero
dependencies on other project modules.
"""

import logging
import os
import sys

from dotenv import load_dotenv
from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from openai import OpenAI

# ── Load .env ────────────────────────────────────────────────
load_dotenv()

# ── Logger ───────────────────────────────────────────────────
def get_logger(name: str) -> logging.Logger:
    """Create a module-level logger with a readable format."""
    logger = logging.getLogger(name)
    if not logger.handlers:
        handler = logging.StreamHandler(sys.stdout)
        handler.setFormatter(
            logging.Formatter("%(asctime)s | %(name)-18s | %(levelname)-7s | %(message)s",
                              datefmt="%H:%M:%S")
        )
        logger.addHandler(handler)
    logger.setLevel(logging.INFO)
    return logger

logger = get_logger("config")

# ── Validate API key ────────────────────────────────────────
OPENROUTER_API_KEY = os.environ.get("OPENROUTER_API_KEY", "")
if not OPENROUTER_API_KEY or OPENROUTER_API_KEY.startswith("your_"):
    logger.error("OPENROUTER_API_KEY is missing. Copy .env.example → .env and add your key.")
    sys.exit(1)

# ── Models (all served through OpenRouter) ──────────────────
OPENROUTER_BASE_URL = "https://openrouter.ai/api/v1"
CHAT_MODEL = os.getenv("OPENROUTER_CHAT_MODEL", "openai/gpt-6-luna")
EMBEDDING_MODEL = os.getenv("OPENROUTER_EMBEDDING_MODEL", "openai/text-embedding-3-small")
STT_MODEL = os.getenv("OPENROUTER_STT_MODEL", "openai/whisper-1")
# OpenRouter has no OpenAI TTS model, so we use Kokoro. Voice names are specific
# to each TTS model: if you change this, also update VOICE_IDS in the speaker code.
TTS_MODEL = "hexgrad/kokoro-82m"

# ── Clients ──────────────────────────────────────────────────
# Same OpenAI SDK; only the key and base_url change.
openai_client = OpenAI(api_key=OPENROUTER_API_KEY, base_url=OPENROUTER_BASE_URL)
llm = ChatOpenAI(
    model=CHAT_MODEL,
    api_key=OPENROUTER_API_KEY,
    base_url=OPENROUTER_BASE_URL,
    temperature=0.3,  # ignored by models without temperature support (e.g. gpt-6-luna)
)
embeddings = OpenAIEmbeddings(
    model=EMBEDDING_MODEL,
    api_key=OPENROUTER_API_KEY,
    base_url=OPENROUTER_BASE_URL,
    check_embedding_ctx_length=False,  # send plain text, not OpenAI token IDs
)

logger.info("OpenRouter clients initialised  (model: %s, embeddings: %s)", CHAT_MODEL, EMBEDDING_MODEL)
