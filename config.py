from pathlib import Path

# .env 파일이 있으면 자동 로드
_env_path = Path(__file__).parent / ".env"
if _env_path.exists():
    try:
        from dotenv import load_dotenv
        load_dotenv(_env_path)
    except ImportError:
        pass

MODEL = "claude-sonnet-4-6"
MAX_TOKENS = 2048
JUDGE_TIMEOUT = 25  # seconds per judge
MAX_PROBLEM_LENGTH = 4000
MIN_PROBLEM_LENGTH = 10
