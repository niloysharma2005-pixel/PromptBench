import os
from dotenv import load_dotenv

# Load .env file from backend directory or cwd
env_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), ".env")
load_dotenv(env_path)
load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")
TEST_DATABASE_URL = os.getenv("TEST_DATABASE_URL")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY") or os.getenv("ANTHROPIC_API_KEY")
GEMINI_MODEL = os.getenv("GEMINI_MODEL") or os.getenv("ANTHROPIC_MODEL") or "gemini-3.5-flash"
JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY")

# LLM execution mode: 'live' (calls Gemini API) or 'mock' (offline simulation for testing/demo)
_env_llm_mode = os.getenv("LLM_MODE")
if _env_llm_mode:
    LLM_MODE = _env_llm_mode.lower().strip()
elif os.getenv("ENV") == "testing":
    LLM_MODE = "mock"
elif os.getenv("RUN_LLM_TESTS", "").lower() == "true":
    LLM_MODE = "live"
elif os.getenv("RUN_LLM_TESTS", "").lower() == "false":
    LLM_MODE = "mock"
else:
    LLM_MODE = "live"

if LLM_MODE not in ("live", "mock"):
    raise ValueError(f"Configuration Error: Invalid LLM_MODE '{LLM_MODE}'. Must be 'live' or 'mock'.")

# Deprecated alias preserved for calibration scripts
RUN_LLM_TESTS = (LLM_MODE == "live")

RATE_LIMIT_MESSAGE = os.getenv("RATE_LIMIT_MESSAGE", "30/minute")
RATE_LIMIT_SUBMIT = os.getenv("RATE_LIMIT_SUBMIT", "10/minute")
DAILY_MESSAGE_LIMIT = int(os.getenv("DAILY_MESSAGE_LIMIT", "40"))
DAILY_SUBMIT_LIMIT = int(os.getenv("DAILY_SUBMIT_LIMIT", "5"))
JUDGE_RUNS = int(os.getenv("JUDGE_RUNS", "1" if os.getenv("ENV") == "testing" else "3"))

# Backward compatibility aliases
ANTHROPIC_API_KEY = GEMINI_API_KEY
ANTHROPIC_MODEL = GEMINI_MODEL

def check_test_db_isolation(dev_url: str = None, test_url: str = None):
    d_url = dev_url if dev_url is not None else DATABASE_URL
    t_url = test_url if test_url is not None else TEST_DATABASE_URL
    if d_url and t_url and d_url.strip().rstrip("/") == t_url.strip().rstrip("/"):
        raise RuntimeError(
            "FATAL: TEST_DATABASE_URL cannot equal DATABASE_URL. "
            "Tests must run against an isolated test database to protect development data."
        )

def validate_config(env: str = None, llm_mode: str = None):
    active_env = env if env is not None else os.getenv("ENV")
    active_llm_mode = llm_mode if llm_mode is not None else LLM_MODE

    if active_env == "production" and active_llm_mode == "mock":
        raise ValueError(
            "FATAL: Refusing to start in production with LLM_MODE='mock'. Production must use LLM_MODE='live'."
        )

    missing = []
    if not DATABASE_URL:
        missing.append("DATABASE_URL")
    if not GEMINI_MODEL:
        missing.append("GEMINI_MODEL")
    if not JWT_SECRET_KEY:
        missing.append("JWT_SECRET_KEY")
    
    # GEMINI_API_KEY is required in live mode or non-testing environment
    if active_llm_mode == "live" and not GEMINI_API_KEY:
        missing.append("GEMINI_API_KEY")

    if missing:
        raise ValueError(
            f"Configuration Error: Missing required environment variables: {', '.join(missing)}. "
            f"Please create a .env file or set them in your environment."
        )

# Execute validation on import
validate_config()
