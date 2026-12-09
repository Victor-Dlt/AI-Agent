import os

from dotenv import load_dotenv

load_dotenv()


def _require(name: str) -> str:
    value = os.environ.get(name)
    if value is None:
        raise ValueError(f"Missing required environment variable: {name}")
    return value


API_KEY = _require("API_KEY")
API_URL = _require("API_URL")
MODEL = _require("MODEL")
MAX_TURNS = int(os.environ.get("CODE_AGENT_MAX_TURNS", "20"))
