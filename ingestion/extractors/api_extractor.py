import json
import logging
import time
from datetime import datetime, timezone
from typing import Any, Dict, List

import requests

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("grc_api_extractor")

REQUIRED_FIELDS = {"assessment_id", "entity_id", "risk_score", "status", "updated_at"}


def fetch_page_with_retry(url: str, params: Dict[str, Any], headers: Dict[str, str], max_retries: int = 4) -> Dict[str, Any]:
    for attempt in range(max_retries):
        try:
            resp = requests.get(url, params=params, headers=headers, timeout=30)
            if resp.status_code == 429 or resp.status_code >= 500:
                sleep_s = (2 ** attempt) + 0.5
                logger.warning("Transient HTTP %s; retrying in %.1fs", resp.status_code, sleep_s)
                time.sleep(sleep_s)
                continue
            resp.raise_for_status()
            return resp.json()
        except requests.RequestException as exc:
            if attempt == max_retries - 1:
                raise
            sleep_s = (2 ** attempt) + 0.5
            logger.warning("Request error (%s); retrying in %.1fs", exc, sleep_s)
            time.sleep(sleep_s)
    raise RuntimeError("Exceeded retry limit")


def validate_records(records: List[Dict[str, Any]]) -> tuple[List[Dict[str, Any]], List[Dict[str, Any]]]:
    valid, quarantined = [], []
    for row in records:
        missing = REQUIRED_FIELDS - set(row.keys())
        if missing or row.get("assessment_id") is None or row.get("updated_at") is None:
            quarantined.append({"reason": f"missing_or_null:{sorted(missing)}", "payload": row})
        else:
            row["_ingested_at"] = datetime.now(timezone.utc).isoformat()
            valid.append(row)
    return valid, quarantined


def extract_risk_assessments(base_url: str, api_key: str, updated_since: str) -> Dict[str, Any]:
    headers = {"Authorization": f"Bearer {api_key}", "Accept": "application/json"}
    cursor = None
    all_valid, all_quarantined = [], []

    while True:
        params = {"updated_since": updated_since, "limit": 500}
        if cursor:
            params["cursor"] = cursor

        payload = fetch_page_with_retry(base_url, params=params, headers=headers)
        batch = payload.get("data", [])
        valid, bad = validate_records(batch)
        all_valid.extend(valid)
        all_quarantined.extend(bad)

        cursor = payload.get("next_cursor")
        if not cursor or not batch:
            break

    logger.info("Extracted %d valid records, quarantined %d", len(all_valid), len(all_quarantined))
    return {"valid": all_valid, "quarantined": all_quarantined}


if __name__ == "__main__":
    sample = extract_risk_assessments(
        base_url="https://api.example-grc.internal/v1/risk-assessments",
        api_key="REPLACE_WITH_ENV_SECRET",
        updated_since="2026-12-01T00:00:00Z",
    )
    print(json.dumps({"valid_count": len(sample["valid"]), "quarantined_count": len(sample["quarantined"])}))
