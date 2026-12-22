"""Downloads the watchlist feed to disk. Run nightly before POST /api/v1/lists/reload.

python -m sanctions_screening.downloader https://lists.example.internal/watchlist.csv data/watchlist.csv
"""

import sys
from pathlib import Path

import requests

REQUIRED_COLUMNS = {"uid", "name", "entity_type", "program"}


def download(url: str, destination: Path, timeout: float = 30.0) -> int:
    """Fetches the feed, checks its header, and replaces the destination atomically. Returns bytes written."""
    session = requests.Session()
    response = session.get(url, timeout=timeout)
    response.raise_for_status()
    content = response.content
    header = content.splitlines()[0].decode("utf-8") if content else ""
    missing = REQUIRED_COLUMNS - {c.strip() for c in header.split(",")}
    if missing:
        raise ValueError(f"Feed is missing columns: {sorted(missing)}")
    temporary = destination.with_suffix(".tmp")
    temporary.write_bytes(content)
    temporary.replace(destination)
    return len(content)


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("usage: python -m sanctions_screening.downloader URL DESTINATION")
    written = download(sys.argv[1], Path(sys.argv[2]))
    print(f"Wrote {written} bytes to {sys.argv[2]}")
