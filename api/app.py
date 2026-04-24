import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from api.models import HealthResponse
from api.routers import agents, data, ingestion, orchestration

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    # ── Startup ──────────────────────────────────────────────────────────────
    from memory.cache import enable_cache
    enable_cache()
    from config.settings import ANTHROPIC_API_KEY, SUPABASE_URL, SUPABASE_KEY, PINECONE_API_KEY
    missing = [name for name, val in {
        "ANTHROPIC_API_KEY": ANTHROPIC_API_KEY,
        "SUPABASE_URL":      SUPABASE_URL,
        "SUPABASE_KEY":      SUPABASE_KEY,
        "PINECONE_API_KEY":  PINECONE_API_KEY,
    }.items() if not val]
    if missing:
        logger.warning("Missing env vars (agents will use stub responses): %s", missing)
    else:
        logger.info("All required env vars present")
    logger.info("Venture Pilot API starting up")
    yield
    # ── Shutdown ─────────────────────────────────────────────────────────────
    logger.info("Venture Pilot API shutting down")


def create_app() -> FastAPI:
    app = FastAPI(
        title="Venture Pilot API",
        description=(
            "Multi-Agent AI System for VC Fund Management.\n\n"
            "**Phases:**\n"
            "1. Foundation — Onboarding + Social Media (parallel)\n"
            "2. Scouting — Web scraping → AI discovery → Mail outreach → Diligence (sequential + conditional)\n"
            "3. Pipeline — Pipeline + Mentoring + Reporting (parallel)\n"
            "4. Post Demo Day — Portfolio + Investor (parallel, conditional)\n"
        ),
        version="1.0.0",
        lifespan=lifespan,
        docs_url="/docs",
        redoc_url="/redoc",
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],   # Restrict to your frontend domain in production
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Routers
    app.include_router(orchestration.router)
    app.include_router(agents.router)
    app.include_router(data.router)
    app.include_router(ingestion.router)

    @app.get("/health", response_model=HealthResponse, tags=["Health"],
             summary="Health check")
    async def health():
        from config.settings import ANTHROPIC_API_KEY, SUPABASE_URL, PINECONE_API_KEY
        return HealthResponse(
            status="ok",
            services={
                "anthropic": "configured" if ANTHROPIC_API_KEY else "missing",
                "supabase":  "configured" if SUPABASE_URL      else "missing",
                "pinecone":  "configured" if PINECONE_API_KEY  else "missing",
            },
        )

    return app
