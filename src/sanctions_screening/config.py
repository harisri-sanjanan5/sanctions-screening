"""Runtime configuration from environment variables."""

import os
from dataclasses import dataclass
from pathlib import Path

_DEFAULT_LIST = Path(__file__).resolve().parents[2] / "data" / "watchlist.csv"


@dataclass(frozen=True)
class Settings:
    watchlist_path: Path
    watchlist_url: str | None
    log_level: str

    @classmethod
    def from_env(cls) -> "Settings":
        return cls(
            watchlist_path=Path(os.environ.get("WATCHLIST_PATH", str(_DEFAULT_LIST))),
            watchlist_url=os.environ.get("WATCHLIST_URL") or None,
            log_level=os.environ.get("LOG_LEVEL", "INFO"),
        )
