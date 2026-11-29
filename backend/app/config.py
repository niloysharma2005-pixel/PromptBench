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
ENV = os.getenv("ENV", "development").lower()
USE_MOCK_LLM = os.getenv("USE_MOCK_LLM", "true" if ENV == "testing" else "false").lower() == "true"
RUN_LLM_TESTS = os.getenv("RUN_LLM_TESTS", "false").lower() == "true"
RATE_LIMIT_AUTH = os.getenv("RATE_LIMIT_AUTH", "1000/minute" if ENV == "testing" else "10/minute")
RATE_LIMIT_MESSAGE = os.getenv("RATE_LIMIT_MESSAGE", "30/minute")
RATE_LIMIT_SUBMIT = os.getenv("RATE_LIMIT_SUBMIT", "10/minute")
JUDGE_RUNS = int(os.getenv("JUDGE_RUNS", "1" if ENV == "testing" else "3"))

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

def validate_config(env: str = None, use_mock_llm: bool = None):
    active_env = (env if env is not None else os.getenv("ENV", ENV)).lower()
    if use_mock_llm is not None:
        active_mock = use_mock_llm
    elif os.getenv("USE_MOCK_LLM") is not None:
        active_mock = os.getenv("USE_MOCK_LLM").lower() == "true"
    else:
        active_mock = USE_MOCK_LLM

    if active_mock and active_env == "production":
        raise ValueError("Configuration Error: USE_MOCK_LLM cannot be true in production environment.")

    missing = []
    if not DATABASE_URL:
        missing.append("DATABASE_URL")
    if not GEMINI_MODEL:
        missing.append("GEMINI_MODEL")
    if not JWT_SECRET_KEY:
        missing.append("JWT_SECRET_KEY")
    
    # GEMINI_API_KEY is required unless we are running tests and RUN_LLM_TESTS is False.
    # However, to be safe and match requirements, we check it generally.
    if not GEMINI_API_KEY and (RUN_LLM_TESTS or active_env != "testing"):
        missing.append("GEMINI_API_KEY")

    if missing:
        raise ValueError(
            f"Configuration Error: Missing required environment variables: {', '.join(missing)}. "
            f"Please create a .env file or set them in your environment."
        )

# Execute validation on import
validate_config()
