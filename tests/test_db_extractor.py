from ingestion.db_extractor import (
    build_incremental_query,
    extract_incremental_records,
    write_extract_artifacts,
)


def test_build_incremental_query_with_and_without_watermark():
    sql_init, params_init = build_incremental_query("ledger_risk_events", "updated_at", None)
    assert "WHERE" not in sql_init
    assert params_init == []

    wm = "2026-12-09T00:00:00Z"
    sql_inc, params_inc = build_incremental_query("ledger_risk_events", "updated_at", wm)
    assert "WHERE updated_at >= %s" in sql_inc
    assert params_inc == [wm]


def test_extract_and_write_artifacts(tmp_path):
    rows = [
        {
            "assessment_id": "A-1",
            "customer_id": "C-1",
            "risk_score": 40,
            "risk_tier": "low",
            "assessed_at": "2026-12-09T01:00:00Z",
            "updated_at": "2026-12-09T01:00:00Z",
        },
        {
            "assessment_id": "A-2",
            "customer_id": "C-2",
            "risk_score": -5,
            "risk_tier": "low",
            "assessed_at": "2026-12-09T02:00:00Z",
            "updated_at": "2026-12-09T02:00:00Z",
        },
    ]

    result = extract_incremental_records(
        fetch_fn=lambda q, p: rows,
        last_watermark="2026-12-08T00:00:00Z",
    )
    assert len(result["valid_records"]) == 1
    assert len(result["quarantined_records"]) == 1
    assert result["next_watermark"] == "2026-12-09T01:00:00Z"

    paths = write_extract_artifacts(result, tmp_path)
    assert paths["valid"].exists()
    assert paths["quarantine"].exists()
    assert paths["manifest"].exists()