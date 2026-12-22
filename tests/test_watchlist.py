from sanctions_screening.watchlist import WatchlistStore, file_version, read_entries


def test_reads_entries_with_aliases_and_optional_fields(entries):
    kestrin = next(e for e in entries if e.uid == "AWL-0001")
    assert kestrin.aliases == ("Boris Kestrin", "B. Kestrin")
    assert kestrin.country == "RU"
    assert kestrin.year_of_birth == 1968

    vessel = next(e for e in entries if e.uid == "AWL-0015")
    assert vessel.entity_type == "vessel"
    assert vessel.year_of_birth is None


def test_every_entry_has_unique_uid(entries):
    uids = [e.uid for e in entries]
    assert len(uids) == len(set(uids))


def test_version_is_content_hash(tmp_path):
    path = tmp_path / "list.csv"
    path.write_text("uid,name,entity_type,program\nX-1,Test Person,individual,DEMO\n", encoding="utf-8")
    version = file_version(path)
    assert version.startswith("sha256:")
    assert len(version) == len("sha256:") + 16


def test_reload_picks_up_new_entries(tmp_path):
    path = tmp_path / "list.csv"
    path.write_text("uid,name,entity_type,program\nX-1,Test Person,individual,DEMO\n", encoding="utf-8")
    store = WatchlistStore(path)
    assert len(store.entries) == 1

    with path.open("a", encoding="utf-8") as handle:
        handle.write("X-2,Second Person,individual,DEMO\n")
    store.reload()

    assert [e.uid for e in store.entries] == ["X-1", "X-2"]
    assert len(read_entries(path)) == 2
