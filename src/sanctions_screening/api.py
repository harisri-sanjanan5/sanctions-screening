"""HTTP API.

POST /api/v1/screen is the contract payments-hub calls for every debtor and creditor.
The service is advisory: it reports potential matches; holding and releasing payments is the
caller's responsibility, and a human analyst always makes the final call.
"""

import logging
import uuid
from contextlib import asynccontextmanager

from fastapi import FastAPI, Header, Request

from . import __version__
from .audit import record_decision
from .config import Settings
from .matching import Outcome, screen
from .models import BatchRequest, BatchResponse, CandidateView, ListInfo, ScreenRequest, ScreenResponse
from .watchlist import WatchlistStore

log = logging.getLogger("sanctions_screening")


def create_app(settings: Settings | None = None) -> FastAPI:
    settings = settings or Settings.from_env()
    logging.basicConfig(level=settings.log_level, format="%(asctime)s %(levelname)s %(name)s %(message)s")

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        app.state.store = WatchlistStore(settings.watchlist_path)
        log.info("Loaded %d watchlist entries, version %s", len(app.state.store.entries), app.state.store.version)
        yield

    app = FastAPI(
        title="Aurenor sanctions-screening",
        version=__version__,
        description="Fuzzy name screening against sanctions watchlists. All list data is synthetic.",
        lifespan=lifespan,
    )

    def to_response(outcome: Outcome, request_id: str, version: str) -> ScreenResponse:
        best = outcome.best
        return ScreenResponse(
            potential_match=outcome.potential_match,
            matched_entry=best.entry.name if best and outcome.potential_match else None,
            score=best.score if best else 0.0,
            list_version=version,
            request_id=request_id,
            candidates=[
                CandidateView(
                    uid=c.entry.uid,
                    name=c.entry.name,
                    matched_name=c.matched_name,
                    program=c.entry.program,
                    score=c.score,
                )
                for c in outcome.candidates
            ],
        )

    @app.post("/api/v1/screen", response_model=ScreenResponse, tags=["screening"])
    def screen_one(
        body: ScreenRequest,
        request: Request,
        x_request_id: str | None = Header(None),
        x_caller: str | None = Header(None),
    ) -> ScreenResponse:
        entries, version = request.app.state.store.snapshot()
        request_id = x_request_id or str(uuid.uuid4())
        outcome = screen(body.name, entries)
        record_decision(outcome, request_id, version, x_caller)
        return to_response(outcome, request_id, version)

    @app.post("/api/v1/screen/batch", response_model=BatchResponse, tags=["screening"])
    def screen_batch(body: BatchRequest, request: Request, x_caller: str | None = Header(None)) -> BatchResponse:
        entries, version = request.app.state.store.snapshot()
        results = []
        for item in body.items:
            request_id = str(uuid.uuid4())
            outcome = screen(item.name, entries)
            record_decision(outcome, request_id, version, x_caller)
            results.append(to_response(outcome, request_id, version))
        return BatchResponse(results=results, list_version=version)

    @app.get("/api/v1/lists", response_model=ListInfo, tags=["lists"])
    def list_info(request: Request) -> ListInfo:
        store: WatchlistStore = request.app.state.store
        return ListInfo(
            version=store.version,
            entries=len(store.entries),
            loaded_at=store.loaded_at.isoformat(),
            source=str(store.path.name),
        )

    @app.post("/api/v1/lists/reload", response_model=ListInfo, tags=["lists"])
    def reload(request: Request) -> ListInfo:
        store: WatchlistStore = request.app.state.store
        store.reload()
        log.info("Watchlist reloaded: %d entries", len(store.entries))
        return list_info(request)

    @app.get("/health", tags=["ops"])
    def health() -> dict:
        return {"status": "UP"}

    return app


app = create_app()
