"""
config.py — LLM, embeddings, and audio client setup for SnackStack (via OpenRouter).
"""

import os
from dotenv import load_dotenv
from openai import OpenAI
from langchain_openai import ChatOpenAI, OpenAIEmbeddings

load_dotenv()

OPENROUTER_API_KEY = os.environ.get("OPENROUTER_API_KEY", "")
if not OPENROUTER_API_KEY or OPENROUTER_API_KEY.startswith("your_"):
    raise RuntimeError("Set OPENROUTER_API_KEY in your .env file or environment.")

# ---------- Models (all served through OpenRouter) ----------
OPENROUTER_BASE_URL = "https://openrouter.ai/api/v1"
CHAT_MODEL = os.getenv("OPENROUTER_CHAT_MODEL", "openai/gpt-6-luna")
EMBEDDING_MODEL = os.getenv("OPENROUTER_EMBEDDING_MODEL", "openai/text-embedding-3-small")
STT_MODEL = os.getenv("OPENROUTER_STT_MODEL", "openai/whisper-1")
# OpenRouter has no OpenAI TTS model, so we use Kokoro. Voice names are specific
# to each TTS model: if you change this, also update VOICE_IDS in the speaker code.
TTS_MODEL = "hexgrad/kokoro-82m"

# ---------- Audio client (for Whisper / TTS) ----------
# Same OpenAI SDK; only the key and base_url change.
openai_client = OpenAI(api_key=OPENROUTER_API_KEY, base_url=OPENROUTER_BASE_URL)

# ---------- LangChain LLM ----------
llm = ChatOpenAI(
    model=CHAT_MODEL,
    api_key=OPENROUTER_API_KEY,
    base_url=OPENROUTER_BASE_URL,
    temperature=0.2,  # ignored by models without temperature support (e.g. gpt-6-luna)
)

# ---------- Embeddings (for RAG) ----------
embeddings = OpenAIEmbeddings(
    model=EMBEDDING_MODEL,
    api_key=OPENROUTER_API_KEY,
    base_url=OPENROUTER_BASE_URL,
    check_embedding_ctx_length=False,  # send plain text, not OpenAI token IDs
)
