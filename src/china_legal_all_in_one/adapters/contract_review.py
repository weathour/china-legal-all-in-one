"""Adapter for the bundled contract-review-pro module."""

from __future__ import annotations

import contextlib
import io
import sys
from pathlib import Path
from typing import Any


def review_contract(
    contract_root: Path,
    contract_text: str,
    contract_name: str,
    user_context: dict[str, Any],
    review_depth: str,
    output_dir: Path,
) -> dict[str, Any]:
    """Run contract-review-pro's full Markdown review workflow."""
    contract_root = contract_root.resolve()
    output_dir = output_dir.resolve()
    output_dir.mkdir(parents=True, exist_ok=True)

    contract_root_text = str(contract_root)
    if contract_root_text not in sys.path:
        sys.path.insert(0, contract_root_text)

    log_buffer = io.StringIO()
    with contextlib.redirect_stdout(log_buffer), contextlib.redirect_stderr(log_buffer):
        from main import quick_review

        raw_result = quick_review(
            contract_text=contract_text,
            contract_name=contract_name,
            user_context=user_context,
            review_depth=review_depth,
            output_dir=str(output_dir),
        )

    logs = [line for line in log_buffer.getvalue().splitlines() if line.strip()]
    analysis = raw_result.get("analysis_result", {})
    risk_report = raw_result.get("risk_report", {})

    return {
        "status": "ok",
        "module": "contract-review-pro",
        "contract_name": contract_name,
        "review_depth": review_depth,
        "identified_type": analysis.get("identified_type", "未知"),
        "output_dir": str(output_dir),
        "files": {
            "opinion": raw_result.get("opinion_file"),
            "annotated": raw_result.get("annotated_file"),
        },
        "risk_summary": risk_report.get("summary", {}),
        "total_risks": risk_report.get("total_risks", 0),
        "label_distribution": risk_report.get("label_distribution", {}),
        "radar_data": risk_report.get("radar_data", {}),
        "clauses": {
            clause_type: len(clauses)
            for clause_type, clauses in analysis.get("clauses", {}).items()
        },
        "review_config": analysis.get("review_config", {}),
        "logs": logs,
        "raw_result": raw_result,
    }
