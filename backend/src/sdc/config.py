"""Runtime settings. Override any field with an ``SDC_`` environment variable or a ``.env`` file.

Example: ``SDC_LLM_PROVIDER=bedrock SDC_BEDROCK_MODEL_ID=<model-or-inference-profile-id>``.
Never put credentials here - boto3 picks them up from the environment / execution role.
"""

from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic_settings import BaseSettings, SettingsConfigDict

# backend/src/sdc/config.py -> parents[3] is the repo root
REPO_ROOT = Path(__file__).resolve().parents[3]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="SDC_", env_file=".env", extra="ignore")

    data_dir: Path = REPO_ROOT / "data"
    batch_dir: Path = REPO_ROOT / "backend" / ".out" / "settlement_batch"

    aws_region: str = "us-east-1"

    # "fake" = deterministic offline LLM so the app and tests run without AWS.
    llm_provider: Literal["fake", "bedrock"] = "fake"
    bedrock_model_id: str = ""  # required when llm_provider == "bedrock"

    # "local" = keyword search over data/sops. "bedrock_kb" = Bedrock Knowledge Base (Sprint 2.3).
    retriever: Literal["local", "bedrock_kb"] = "local"
    knowledge_base_id: str = ""

    # Agent controls
    step_budget: int = 25  # LangGraph recursion limit per run
    min_confidence: float = 0.6  # below this the agent escalates instead of proposing

    cors_origins: list[str] = ["http://localhost:5173"]


@lru_cache
def get_settings() -> Settings:
    return Settings()
