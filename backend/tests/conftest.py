import pytest
from fastapi.testclient import TestClient

from sdc.agent.deps import AgentDeps, build_deps
from sdc.api.main import create_app
from sdc.api.service import CopilotService
from sdc.config import REPO_ROOT, Settings


@pytest.fixture
def settings(tmp_path) -> Settings:
    # Always offline: fake LLM + local retriever, regardless of the developer's env vars.
    return Settings(
        data_dir=REPO_ROOT / "data",
        batch_dir=tmp_path / "batch",
        llm_provider="fake",
        retriever="local",
    )


@pytest.fixture
def deps(settings) -> AgentDeps:
    return build_deps(settings)


@pytest.fixture
def service(settings, deps) -> CopilotService:
    return CopilotService(settings, deps)


@pytest.fixture
def client(settings, service) -> TestClient:
    return TestClient(create_app(settings, service))
