def test_screen_hit_matches_payments_hub_contract(client):
    response = client.post("/api/v1/screen", json={"name": "Kestrin, Borislav", "country": "us"})
    assert response.status_code == 200
    body = response.json()
    # Fields read by payments-hub SanctionsServiceClient.ScreenResponse
    assert body["potentialMatch"] is True
    assert body["matchedEntry"] == "Borislav Kestrin"
    assert body["score"] == 1.0
    assert body["listVersion"].startswith("sha256:")
    assert body["candidates"][0]["uid"] == "AWL-0001"


def test_screen_clear(client):
    body = client.post("/api/v1/screen", json={"name": "Lindqvist Irrigation Services"}).json()
    assert body["potentialMatch"] is False
    assert body["matchedEntry"] is None


def test_request_id_is_echoed(client):
    body = client.post("/api/v1/screen", json={"name": "Maria Garcia"}, headers={"X-Request-Id": "req-123"}).json()
    assert body["requestId"] == "req-123"


def test_blank_name_is_rejected(client):
    assert client.post("/api/v1/screen", json={"name": "   "}).status_code == 422
    assert client.post("/api/v1/screen", json={}).status_code == 422


def test_batch_screening(client):
    response = client.post(
        "/api/v1/screen/batch",
        json={"items": [{"name": "Borislav Kestrin"}, {"name": "Maria Garcia"}, {"name": "MV Ashen Lotus"}]},
    )
    assert response.status_code == 200
    results = response.json()["results"]
    assert [r["potentialMatch"] for r in results] == [True, False, True]


def test_batch_rejects_empty_list(client):
    assert client.post("/api/v1/screen/batch", json={"items": []}).status_code == 422


def test_list_info(client):
    body = client.get("/api/v1/lists").json()
    assert body["entries"] == 28
    assert body["source"] == "watchlist.csv"


def test_reload_adds_new_names(client):
    with client.list_path.open("a", encoding="utf-8") as handle:
        handle.write("AWL-0999,Quillan Varrow Seddick,individual,DEMO-ALPHA,,GB,1990\n")
    assert client.post("/api/v1/lists/reload").json()["entries"] == 29
    assert client.post("/api/v1/screen", json={"name": "Quillan Varrow Seddick"}).json()["potentialMatch"]


def test_audit_line_is_written(client, caplog):
    caplog.set_level("INFO", logger="sanctions_screening.audit")
    client.post("/api/v1/screen", json={"name": "Borislav Kestrin"}, headers={"X-Caller": "payments-hub"})
    lines = [r.getMessage() for r in caplog.records if r.name == "sanctions_screening.audit"]
    assert any('"potential_match": true' in line and '"caller": "payments-hub"' in line for line in lines)


def test_health(client):
    assert client.get("/health").json() == {"status": "UP"}
