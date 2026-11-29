import os
import logging
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from fastapi.responses import JSONResponse
from sqlalchemy import text
from backend.app.limiter import limiter
from backend.app.auth import router as auth_router
from backend.app.questions import router as questions_router
from backend.app.submissions import router as submissions_router
from backend.app.evaluations import router as evaluations_router
from backend.app.config import validate_config
from backend.app.db import SessionLocal

logger = logging.getLogger("main")

# Run configuration check on startup
validate_config()

# Disable debug mode in production
is_prod = os.getenv("ENV", "").lower() == "production"
app = FastAPI(title="PromptBench API", version="1.0.0", debug=False if is_prod else False)
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

# CORS middleware configuration supporting both CORS_ORIGINS and ALLOWED_ORIGINS
default_origins = "http://localhost:5173,http://127.0.0.1:5173"
raw_origins = os.getenv("CORS_ORIGINS") or os.getenv("ALLOWED_ORIGINS", default_origins)
origins = [o.strip() for o in raw_origins.split(",") if o.strip()]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount Routers under /api
app.include_router(auth_router, prefix="/api")
app.include_router(questions_router, prefix="/api")
app.include_router(submissions_router, prefix="/api")
app.include_router(evaluations_router, prefix="/api")

@app.get("/health")
@app.get("/api/health")
def health():
    db = SessionLocal()
    try:
        db.execute(text("SELECT 1"))
        db_status = "connected"
    except Exception as e:
        logger.error(f"Database health check failed: {e}", exc_info=True)
        return JSONResponse(
            status_code=503,
            content={"status": "degraded", "database": "unavailable"}
        )
    finally:
        db.close()
    return {"status": "ok", "database": db_status}

