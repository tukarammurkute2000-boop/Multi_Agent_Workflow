import os
from dotenv import load_dotenv

load_dotenv()

# ── LLM ───────────────────────────────────────────────────────────────────────
ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY")
OPENAI_API_KEY    = os.getenv("OPENAI_API_KEY")          # optional: used as judge fallback

# ── Database ──────────────────────────────────────────────────────────────────
SUPABASE_URL  = os.getenv("SUPABASE_URL")
SUPABASE_KEY  = os.getenv("SUPABASE_KEY")
DATABASE_URL  = os.getenv("DATABASE_URL")                # Postgres — for LangGraph checkpointer

# ── Pinecone (RAG vector store) ───────────────────────────────────────────────
PINECONE_API_KEY      = os.getenv("PINECONE_API_KEY")
PINECONE_INDEX_NAME   = os.getenv("PINECONE_INDEX_NAME", "venture-pilot")
PINECONE_ENVIRONMENT  = os.getenv("PINECONE_ENVIRONMENT", "us-east-1")   # AWS region

# ── Email ─────────────────────────────────────────────────────────────────────
SENDGRID_API_KEY = os.getenv("SENDGRID_API_KEY")

# ── Web Scraping ──────────────────────────────────────────────────────────────
APIFY_API_TOKEN = os.getenv("APIFY_API_TOKEN")

# ── Social Media ──────────────────────────────────────────────────────────────
TWITTER_API_KEY       = os.getenv("TWITTER_API_KEY")
TWITTER_API_SECRET    = os.getenv("TWITTER_API_SECRET")
TWITTER_ACCESS_TOKEN  = os.getenv("TWITTER_ACCESS_TOKEN")
TWITTER_ACCESS_SECRET = os.getenv("TWITTER_ACCESS_SECRET")
LINKEDIN_CLIENT_ID     = os.getenv("LINKEDIN_CLIENT_ID")
LINKEDIN_CLIENT_SECRET = os.getenv("LINKEDIN_CLIENT_SECRET")

# ── Google ────────────────────────────────────────────────────────────────────
GOOGLE_SERVICE_ACCOUNT_JSON = os.getenv("GOOGLE_SERVICE_ACCOUNT_JSON")
