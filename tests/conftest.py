from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from sanctions_screening.api import create_app
from sanctions_screening.config import Settings
from sanctions_screening.watchlist import read_entries

DATA = Path(__file__).resolve().parents[1] / "data" / "watchlist.csv"


@pytest.fixture(scope="session")
def entries():
    return read_entries(DATA)


@pytest.fixture
def client(tmp_path):
    list_copy = tmp_path / "watchlist.csv"
    list_copy.write_bytes(DATA.read_bytes())
    app = create_app(Settings(watchlist_path=list_copy, watchlist_url=None, log_level="WARNING"))
    with TestClient(app) as test_client:
        test_client.list_path = list_copy
        yield test_client
