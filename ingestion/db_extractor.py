from __future__ import annotations

import json
import logging
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional

from ingestion.schema_validator import validate_batch

logger = logging.getLogger(__name__)


def build_incremental_query(
    table_name: str,
    watermark_column: str,
    last_watermark: Optional[str],
) -> tuple[str, List[Any]]:
    if last_watermark:
        sql = (
            f"SELECT * FROM {table_name} "
            f"WHERE {watermark_column} >= %s "
            f"ORDER BY {watermark_column} ASC"
        )
        return sql, [last_watermark]

    sql = f"SELECT * FROM {table_name} ORDER BY {watermark_column} ASC"
    return sql, []


def extract_incremental_records(
    fetch_fn: Callable[[str, List[Any]], List[Dict[str, Any]]],
    table_name: str = "ledger_risk_events",
    watermark_column: str = "updated_at",
    last_watermark: Optional[str] = None,
) -> Dict[str, Any]:
    query, params = build_incremental_query(table_name, watermark_column, last_watermark)
    logger.info("Executing incremental extract on %s with watermark=%s", table_name, last_watermark)

    raw_rows = fetch_fn(query, params)
    validation = validate_batch(raw_rows)

    next_watermark = last_watermark
    for row in validation.valid_records:
        ts = row.get(watermark_column)
        if ts is not None:
            ts_str = ts.isoformat() if isinstance(ts, datetime) else str(ts)
            if next_watermark is None or ts_str > next_watermark:
                next_watermark = ts_str

    return {
        "extracted_at": datetime.now(timezone.utc).isoformat(),
        "source_table": table_name,
        "previous_watermark": last_watermark,
        "next_watermark": next_watermark,
        "valid_records": validation.valid_records,
        "quarantined_records": validation.quarantined_records,
    }


def write_extract_artifacts(result: Dict[str, Any], output_dir: str | Path) -> Dict[str, Path]:
    out_path = Path(output_dir)
    out_path.mkdir(parents=True, exist_ok=True)

    valid_file = out_path / "valid_extract.jsonl"
    quarantine_file = out_path / "quarantine_extract.jsonl"
    manifest_file = out_path / "extract_manifest.json"

    with valid_file.open("w", encoding="utf-8") as vf:
        for item in result["valid_records"]:
            vf.write(json.dumps(item, default=str) + "\n")

    with quarantine_file.open("w", encoding="utf-8") as qf:
        for item in result["quarantined_records"]:
            qf.write(json.dumps(item, default=str) + "\n")

    manifest = {
        k: v for k, v in result.items() if k not in {"valid_records", "quarantined_records"}
    }
    manifest["valid_count"] = len(result["valid_records"])
    manifest["quarantined_count"] = len(result["quarantined_records"])
    manifest_file.write_text(json.dumps(manifest, indent=2), encoding="utf-8")

    return {
        "valid": valid_file,
        "quarantine": quarantine_file,
        "manifest": manifest_file,
    }