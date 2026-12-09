from unittest.mock import MagicMock, patch
import requests
import pytest

from ingestion.extractors.api_extractor import (
    extract_risk_assessments,
    fetch_page_with_retry,
    validate_records,
)


def _mock_response(status_code: int, payload: dict | None = None, raise_for_status: Exception | None = None) -> MagicMock:
    resp = MagicMock()
    resp.status_code = status_code
    resp.json.return_value = payload or {}
    if raise_for_status:
        resp.raise_for_status.side_effect = raise_for_status
    else:
        resp.raise_for_status.return_value = None
    return resp


def test_validate_records_separates_valid_and_quarantined():
    rows = [
        {
            "assessment_id": "A-1",
            "entity_id": "E-10",
            "risk_score": 42,
            "status": "OPEN",
            "updated_at": "2026-12-01T01:00:00Z",
        },
        {
            "assessment_id": "A-2",
            "entity_id": "E-11",
            "risk_score": 80,
            "status": "OPEN",
        },
    ]
    valid, quarantined = validate_records(rows)
    assert len(valid) == 1
    assert valid[0]["assessment_id"] == "A-1"
    assert "_ingested_at" in valid[0]
    assert len(quarantined) == 1
    assert quarantined[0]["payload"]["assessment_id"] == "A-2"


def test_fetch_page_with_retry_retries_transient_status():
    r1 = _mock_response(503)
    r2 = _mock_response(200, {"data": []})
    with patch("ingestion.extractors.api_extractor.requests.get", side_effect=[r1, r2]) as mock_get, patch(
        "ingestion.extractors.api_extractor.time.sleep"
    ) as mock_sleep:
        out = fetch_page_with_retry("https://example.test/api", {}, {}, max_retries=3)
    assert out == {"data": []}
    assert mock_get.call_count == 2
    assert mock_sleep.call_count == 1


def test_extract_risk_assessments_paginates_cursor():
    page1 = _mock_response(
        200,
        {
            "data": [
                {
                    "assessment_id": "A-1",
                    "entity_id": "E-1",
                    "risk_score": 25,
                    "status": "CLOSED",
                    "updated_at": "2026-12-01T02:00:00Z",
                }
            ],
            "next_cursor": "cur_2",
        },
    )
    page2 = _mock_response(
        200,
        {
            "data": [
                {
                    "assessment_id": "A-2",
                    "entity_id": "E-2",
                    "risk_score": 90,
                    "status": "OPEN",
                    "updated_at": "2026-12-01T03:00:00Z",
                }
            ],
            "next_cursor": None,
        },
    )
    with patch("ingestion.extractors.api_extractor.requests.get", side_effect=[page1, page2]):
        result = extract_risk_assessments("https://example.test/api", "secret", "2026-12-01T00:00:00Z")
    assert len(result["valid"]) == 2
    assert len(result["quarantined"]) == 0