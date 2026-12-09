from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, Iterable, List, Tuple


REQUIRED_RISK_ASSESSMENT_FIELDS: Dict[str, type] = {
    "assessment_id": str,
    "customer_id": str,
    "risk_score": (int, float),
    "risk_tier": str,
    "assessed_at": str,
}

ALLOWED_RISK_TIERS = {"LOW", "MEDIUM", "HIGH", "CRITICAL"}


@dataclass
class ValidationResult:
    valid_records: List[Dict[str, Any]]
    quarantined_records: List[Dict[str, Any]]

    @property
    def valid_count(self) -> int:
        return len(self.valid_records)

    @property
    def quarantined_count(self) -> int:
        return len(self.quarantined_records)


def validate_record(record: Dict[str, Any]) -> Tuple[bool, List[str]]:
    errors: List[str] = []

    if not isinstance(record, dict):
        return False, ["record_not_a_dict"]

    for field, expected_type in REQUIRED_RISK_ASSESSMENT_FIELDS.items():
        if field not in record or record[field] is None or str(record[field]).strip() == "":
            errors.append(f"missing_or_empty:{field}")
            continue

        value = record[field]
        if field == "risk_score" and isinstance(value, bool):
            errors.append("invalid_type:risk_score")
            continue

        if not isinstance(value, expected_type):
            errors.append(f"invalid_type:{field}")

    tier = str(record.get("risk_tier", "")).upper().strip()
    if tier and tier not in ALLOWED_RISK_TIERS:
        errors.append(f"invalid_risk_tier:{tier}")

    score = record.get("risk_score")
    if isinstance(score, (int, float)) and not isinstance(score, bool):
        if score < 0 or score > 100:
            errors.append("risk_score_out_of_range")

    return len(errors) == 0, errors

def validate_batch(records: Iterable[Dict[str, Any]]) -> ValidationResult:
    valid: List[Dict[str, Any]] = []
    quarantined: List[Dict[str, Any]] = []

    for rec in records:
        is_valid, reasons = validate_record(rec)
        if is_valid:
            normalized = dict(rec)
            normalized["risk_tier"] = str(normalized["risk_tier"]).upper().strip()
            valid.append(normalized)
        else:
            quarantined.append({
                "payload": rec,
                "quarantine_reasons": reasons,
            })

    return ValidationResult(valid_records=valid, quarantined_records=quarantined)