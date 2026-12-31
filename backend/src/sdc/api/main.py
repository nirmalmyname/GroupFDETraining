"""FastAPI front door for the ops console. Run: ``uv run sdc-api`` (http://localhost:8000/docs)."""

from typing import Annotated

from fastapi import APIRouter, Depends, FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware

from sdc import __version__
from sdc.api.schemas import HealthResponse, RunView
from sdc.api.service import ConflictError, CopilotService, NotFoundError
from sdc.config import Settings, get_settings
from sdc.domain.models import BreakStatus, Decision, TradeBreak
from sdc.observability.logging import configure_logging

router = APIRouter(prefix="/api")


def get_service(request: Request) -> CopilotService:
    return request.app.state.service


Service = Annotated[CopilotService, Depends(get_service)]


@router.get("/health")
def health(service: Service) -> HealthResponse:
    return HealthResponse(
        status="ok", version=__version__, llm_provider=service.deps.settings.llm_provider
    )


@router.get("/breaks")
def list_breaks(service: Service, status: BreakStatus | None = None) -> list[TradeBreak]:
    """Newest first. ``?status=open`` returns today's queue only."""
    return service.deps.store.list_breaks(status)


@router.get("/breaks/{break_id}")
def get_break(break_id: str, service: Service) -> TradeBreak:
    brk = service.deps.store.get_break(break_id)
    if brk is None:
        raise HTTPException(404, f"Break {break_id} not found")
    return brk


@router.get("/breaks/{break_id}/run")
def get_run(break_id: str, service: Service) -> RunView:
    try:
        return service.view(break_id)
    except NotFoundError as exc:
        raise HTTPException(404, f"Break {break_id} not found") from exc


@router.post("/breaks/{break_id}/triage")
def triage(break_id: str, service: Service) -> RunView:
    try:
        return service.triage(break_id)
    except NotFoundError as exc:
        raise HTTPException(404, f"Break {break_id} not found") from exc
    except ConflictError as exc:
        raise HTTPException(409, str(exc)) from exc


@router.post("/breaks/{break_id}/decision")
def decide(break_id: str, decision: Decision, service: Service) -> RunView:
    try:
        return service.decide(break_id, decision)
    except NotFoundError as exc:
        raise HTTPException(404, f"Break {break_id} not found") from exc
    except ConflictError as exc:
        raise HTTPException(409, str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from exc


def create_app(settings: Settings | None = None, service: CopilotService | None = None) -> FastAPI:
    settings = settings or get_settings()
    configure_logging()
    app = FastAPI(title="Settlement Desk Copilot API", version=__version__)
    app.state.service = service or CopilotService(settings)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_methods=["GET", "POST"],
        allow_headers=["*"],
    )
    app.include_router(router)
    return app


app = create_app()


def run() -> None:
    import uvicorn

    uvicorn.run("sdc.api.main:app", host="127.0.0.1", port=8000, reload=True)
