"""Watchlist loading and versioning.

Every screening decision records the version of the list it was made against, so that a
decision can be reproduced later: "on 21 Dec, against list sha256:ab12..., this name scored 0.81".
"""

import csv
import hashlib
import threading
from dataclasses import dataclass, field
from datetime import UTC, datetime
from pathlib import Path

from .normalize import normalise, tokens


@dataclass(frozen=True)
class WatchlistEntry:
    uid: str
    name: str
    entity_type: str  # individual | entity | vessel
    program: str
    aliases: tuple[str, ...] = ()
    country: str | None = None
    year_of_birth: int | None = None
    # Precomputed forms of the name and every alias, for matching.
    normalised_names: tuple[str, ...] = field(default=(), compare=False)
    name_tokens: tuple[tuple[str, ...], ...] = field(default=(), compare=False)

    @classmethod
    def create(cls, uid, name, entity_type, program, aliases=(), country=None, year_of_birth=None):
        all_names = (name, *aliases)
        return cls(
            uid=uid,
            name=name,
            entity_type=entity_type,
            program=program,
            aliases=tuple(aliases),
            country=country,
            year_of_birth=year_of_birth,
            normalised_names=tuple(normalise(n) for n in all_names),
            name_tokens=tuple(tuple(tokens(n)) for n in all_names),
        )

    def display_name(self, index: int) -> str:
        """The primary name, or the alias at position index - 1."""
        return self.name if index == 0 else self.aliases[index - 1]


def file_version(path: Path) -> str:
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    return f"sha256:{digest[:16]}"


def read_entries(path: Path) -> list[WatchlistEntry]:
    entries = []
    with path.open(newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            aliases = tuple(a.strip() for a in (row.get("aliases") or "").split(";") if a.strip())
            yob = (row.get("year_of_birth") or "").strip()
            entries.append(
                WatchlistEntry.create(
                    uid=row["uid"].strip(),
                    name=row["name"].strip(),
                    entity_type=row["entity_type"].strip(),
                    program=row["program"].strip(),
                    aliases=aliases,
                    country=(row.get("country") or "").strip().upper() or None,
                    year_of_birth=int(yob) if yob else None,
                )
            )
    return entries


class WatchlistStore:
    """Holds the active watchlist and swaps it atomically on reload."""

    def __init__(self, path: Path):
        self.path = Path(path)
        self._lock = threading.Lock()
        self.entries: list[WatchlistEntry] = read_entries(self.path)
        self.version: str = file_version(self.path)
        self.loaded_at: datetime = datetime.now(UTC)

    def reload(self) -> None:
        """Re-read the list from disk, e.g. after the nightly feed has been downloaded."""
        entries = read_entries(self.path)
        with self._lock:
            self.entries = entries
            self.loaded_at = datetime.now(UTC)

    def snapshot(self) -> tuple[list[WatchlistEntry], str]:
        with self._lock:
            return self.entries, self.version
