"""Structured audit trail for every screening decision.

One JSON line per decision on the `sanctions_screening.audit` logger. In production these lines go
to the bank's immutable log store; retention follows the record-keeping policy for sanctions.
"""

import json
import logging
from datetime import UTC, datetime

from .matching import Outcome

audit_logger = logging.getLogger("sanctions_screening.audit")


def record_decision(outcome: Outcome, request_id: str, list_version: str, caller: str | None) -> dict:
    best = outcome.best
    event = {
        "event": "screening_decision",
        "at": datetime.now(UTC).isoformat(),
        "request_id": request_id,
        "caller": caller or "unknown",
        "list_version": list_version,
        "screened_name": outcome.screened_name,
        "potential_match": outcome.potential_match,
        "matched_uid": best.entry.uid if best and outcome.potential_match else None,
        "top_score": best.score if best else 0.0,
    }
    audit_logger.info(json.dumps(event, ensure_ascii=False))
    return event
