"""Adapter for the bundled contract-review-pro module."""

from __future__ import annotations

import contextlib
import io
import sys
from pathlib import Path
from typing import Any


def apply_contract_review_compat_patches(contract_root: Path) -> None:
    """Patch known upstream syntax incompatibilities for Python 3.11."""
    document_generator = contract_root / "scripts" / "document_generator.py"
    if not document_generator.exists():
        return

    text = document_generator.read_text(encoding="utf-8")
    replacements = {
        'content += f"- **{risk.get("description", "")}**：{risk.get("impact", "")}\\n"':
            'content += f"- **{risk.get(\'description\', \'\')}**：{risk.get(\'impact\', \'\')}\\n"',
        'content += f"### [{level}] {risk.get("description", "")}\\n"':
            'content += f"### [{level}] {risk.get(\'description\', \'\')}\\n"',
        'content += f"- 法律依据：{risk.get("legal_basis", "待补充")}\\n"':
            'content += f"- 法律依据：{risk.get(\'legal_basis\', \'待补充\')}\\n"',
        'content += f"- 修改建议：{risk.get("suggestion", "")}\\n"':
            'content += f"- 修改建议：{risk.get(\'suggestion\', \'\')}\\n"',
        'content += f"- 影响分析：{risk.get("impact", "")}\\n\\n"':
            'content += f"- 影响分析：{risk.get(\'impact\', \'\')}\\n\\n"',
        "risks_by_level.get('致命风险', [])|length":
            "len(risks_by_level.get('致命风险', []))",
        "risks_by_level.get('重要风险', [])|length":
            "len(risks_by_level.get('重要风险', []))",
        "risks_by_level.get('一般风险', [])|length":
            "len(risks_by_level.get('一般风险', []))",
        "risks_by_level.get('轻微瑕疵', [])|length":
            "len(risks_by_level.get('轻微瑕疵', []))",
    }
    patched = text
    for old, new in replacements.items():
        patched = patched.replace(old, new)
    if patched != text:
        document_generator.write_text(patched, encoding="utf-8")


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

    apply_contract_review_compat_patches(contract_root)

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
