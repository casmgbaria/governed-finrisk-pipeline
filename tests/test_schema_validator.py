from ingestion.schema_validator import validate_batch, validate_record


def test_validate_record_valid_and_normalizes_tier():
    rec = {
        "assessment_id": "A-101",
        "customer_id": "C-500",
        "risk_score": 72.5,
        "risk_tier": "high",
        "assessed_at": "2026-12-09T10:00:00Z",
    }
    ok, errors = validate_record(rec)
    assert ok is True
    assert errors == []

    batch = validate_batch([rec])
    assert batch.valid_count == 1
    assert batch.quarantined_count == 0
    assert batch.valid_records[0]["risk_tier"] == "HIGH"


def test_validate_record_rejects_boolean_score_and_bad_tier():
    rec = {
        "assessment_id": "A-102",
        "customer_id": "C-501",
        "risk_score": True,
        "risk_tier": "SEVERE",
        "assessed_at": "2026-12-09T10:05:00Z",
    }
    ok, errors = validate_record(rec)
    assert ok is False
    assert "invalid_type:risk_score" in errors
    assert "invalid_risk_tier:SEVERE" in errors


def test_validate_record_quarantines_out_of_range_score():
    rec = {
        "assessment_id": "A-103",
        "customer_id": "C-502",
        "risk_score": 150,
        "risk_tier": "CRITICAL",
        "assessed_at": "2026-12-09T10:10:00Z",
    }
    batch = validate_batch([rec])
    assert batch.valid_count == 0
    assert batch.quarantined_count == 1
    assert "risk_score_out_of_range" in batch.quarantined_records[0]["quarantine_reasons"]