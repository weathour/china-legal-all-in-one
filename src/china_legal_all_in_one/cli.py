#!/usr/bin/env python3
"""Command line interface for the local China Legal All-in-One suite."""

from __future__ import annotations

import argparse
import contextlib
import csv
import io
import json
import os
import sys
from pathlib import Path

from . import __version__
from . import source_modules
from .adapters.contract_review import review_contract
from .sources import get_connector, list_connectors
from .sources.base import SourceUnavailable


MODULES = {
    "china-lawyer-analyst": {
        "role": "general PRC legal analysis, case engine, and legal update checks",
        "runtime": "primary",
        "keywords": [
            "法律分析",
            "责任",
            "侵权",
            "纠纷",
            "案型",
            "类案",
            "要件",
            "证据清单",
            "审查要点",
            "请求权",
            "担保",
            "建设工程",
            "民法典",
            "司法解释",
            "法规",
            "法律依据",
            "赔偿",
            "诉讼策略",
            "一审",
        ],
    },
    "case-type-guide": {
        "role": "upstream case-type provenance and expansion utilities",
        "runtime": "reference",
        "keywords": ["类案办案要件指南", "上海法院类案", "案型来源", "案型扩展"],
    },
    "contract-review-pro": {
        "role": "contract review, risk tags, clause review, redline strategy",
        "runtime": "primary-for-contract-review",
        "keywords": [
            "合同",
            "协议",
            "合同审查",
            "审查合同",
            "修改意见",
            "风险清单",
            "条款",
            "补充协议",
            "红线",
            "批注",
            "股权转让",
            "增资扩股",
            "对赌",
            "买卖",
            "租赁",
            "借款",
            "担保合同",
            "服务合同",
            "承揽",
            "委托",
            "建设工程合同",
            "工程监理",
            "勘察设计",
            "劳动合同",
            "竞业限制",
            "技术开发",
            "技术转让",
        ],
    },
    "excellent-judgment-doc-skill": {
        "role": "judgment document, legal reasoning, litigation writing quality",
        "runtime": "supporting",
        "keywords": ["裁判文书", "判决书", "说理", "文书", "代理词", "代理意见", "起诉状", "答辩状", "一审"],
    },
    "claude-for-legal-ZH": {
        "role": "practice-area agents and broader legal workflow architecture",
        "runtime": "supporting",
        "keywords": ["合规", "隐私", "数据", "公司治理", "劳动", "知识产权", "监管", "AI治理", "工作流"],
    },
    "mineru-converter-skill": {
        "role": "PDF to Markdown ingestion",
        "runtime": "ingestion",
        "keywords": ["PDF", "pdf", "扫描", "OCR", "转markdown", "转换", "入库"],
    },
    "wechat-article-exporter": {
        "role": "WeChat article export and secondary commentary ingestion",
        "runtime": "ingestion",
        "keywords": ["公众号", "微信文章", "文章导出", "WeChat", "素材", "知识库"],
    },
}

CHECKLIST_ROLES = ("neutral", "plaintiff", "defendant", "中立", "原告", "被告")


def configure_output() -> None:
    for name in ("stdout", "stderr"):
        stream = getattr(sys, name, None)
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")


def suite_root() -> Path:
    env_root = os.environ.get("CHINA_LEGAL_SUITE_ROOT")
    if env_root:
        return Path(env_root).expanduser().resolve()

    here = Path(__file__).resolve()
    candidates = [
        here.parents[2],
        here.parents[1],
        here.parent,
        Path.cwd().resolve(),
    ]
    candidates.extend(Path.cwd().resolve().parents)
    for candidate in candidates:
        if (candidate / "source-repos").exists():
            return candidate
    return here.parents[2]


def module_path(module: str) -> Path:
    return suite_root() / "source-repos" / module


def source_module_hint(module: str) -> str:
    return (
        f"Install the optional source module with "
        f"`python scripts/setup_sources.py fetch {module}` or "
        f"`python scripts/china_legal.py source-modules fetch {module}`."
    )


def source_module_error(module: str, command: str, path: Path | None = None) -> dict:
    target = path or module_path(module)
    return {
        "status": "error",
        "module": module,
        "command": command,
        "path": str(target),
        "error": "optional source module required for this command is not installed",
        "hint": source_module_hint(module),
    }


def source_file_error(module: str, command: str, path: Path) -> dict:
    payload = source_module_error(module, command, path)
    payload["error"] = "required source module file is missing"
    return payload


def add_python_paths(root: Path) -> None:
    for path in (root, root / "tools"):
        text = str(path)
        if text not in sys.path:
            sys.path.insert(0, text)


def print_json(data) -> None:
    print(json.dumps(data, ensure_ascii=False, indent=2, default=str))


def load_capabilities() -> dict:
    path = suite_root() / "references" / "capabilities.json"
    if not path.exists():
        return {
            "status": "missing",
            "path": str(path),
            "modules": {},
        }
    with path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def read_csv_rows(module: str, *parts: str) -> list[dict]:
    path = module_path(module).joinpath(*parts)
    if not path.exists():
        raise FileNotFoundError(str(path))
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def text_matches_contract(value: str, contract_type: str) -> bool:
    if not value:
        return False
    value_lower = value.lower()
    query_lower = contract_type.lower()
    return query_lower in value_lower or value_lower in query_lower


def contract_specificity(value: str, selected_type: str, selected_category: str = "") -> int:
    if text_matches_contract(value, selected_type):
        return 0
    if selected_category and text_matches_contract(value, selected_category):
        return 1
    if "所有合同" in value or "通用" in value:
        return 2
    return 3


def route_text(text: str) -> list[dict]:
    scores = []
    text_lower = text.lower()
    for name, meta in MODULES.items():
        matched = [kw for kw in meta["keywords"] if kw.lower() in text_lower]
        score = len(matched)
        if score:
            scores.append(
                {
                    "module": name,
                    "score": score,
                    "matched_keywords": matched,
                    "role": meta["role"],
                    "runtime": meta["runtime"],
                    "path": str(module_path(name)),
                    "exists": module_path(name).exists(),
                }
            )

    if not scores:
        scores.append(
            {
                "module": "china-lawyer-analyst",
                "score": 0,
                "matched_keywords": [],
                "role": MODULES["china-lawyer-analyst"]["role"],
                "runtime": MODULES["china-lawyer-analyst"]["runtime"],
                "path": str(module_path("china-lawyer-analyst")),
                "exists": module_path("china-lawyer-analyst").exists(),
                "reason": "default legal analysis hub",
            }
        )
    return sorted(scores, key=lambda item: item["score"], reverse=True)


def cmd_list(args) -> int:
    print_json(
        {
            "suite_root": str(suite_root()),
            "modules": {
                name: {
                    "role": meta["role"],
                    "runtime": meta["runtime"],
                    "path": str(module_path(name)),
                    "exists": module_path(name).exists(),
                }
                for name, meta in MODULES.items()
            },
        }
    )
    return 0


def cmd_route(args) -> int:
    print_json({"query": args.text, "routes": route_text(args.text)})
    return 0


def cmd_paths(args) -> int:
    path = module_path(args.module)
    print_json({"module": args.module, "path": str(path), "exists": path.exists()})
    return 0


def cmd_identify(args) -> int:
    root = module_path("china-lawyer-analyst")
    entrypoint = root / "case_identifier.py"
    if not entrypoint.exists():
        print_json(source_module_error("china-lawyer-analyst", "identify", entrypoint))
        return 2
    add_python_paths(root)
    from case_identifier import CaseIdentifier

    identifier = CaseIdentifier(str(root / "data" / "case_types.db"))
    result = identifier.identify(args.text, top_k=args.top_k)
    print_json(result)
    return 0


def cmd_checklist(args) -> int:
    root = module_path("china-lawyer-analyst")
    entrypoint = root / "checklist_generator.py"
    if not entrypoint.exists():
        print_json(source_module_error("china-lawyer-analyst", "checklist", entrypoint))
        return 2
    add_python_paths(root)
    from checklist_framework import UserRole
    from checklist_generator import ChecklistGenerator

    role_map = {
        "neutral": UserRole.NEUTRAL,
        "plaintiff": UserRole.PLAINTIFF,
        "defendant": UserRole.DEFENDANT,
        "中立": UserRole.NEUTRAL,
        "原告": UserRole.PLAINTIFF,
        "被告": UserRole.DEFENDANT,
    }
    generator = ChecklistGenerator(str(root / "data" / "case_types.db"))
    try:
        checklist = generator.generate(args.case_id, role_map[args.role])
    except ValueError as exc:
        print_json(
            {
                "error": str(exc),
                "command": "checklist",
                "case_id": args.case_id,
                "role": args.role,
            }
        )
        return 2
    if args.format == "markdown":
        print(generator.format_markdown(checklist))
    else:
        print_json(checklist)
    return 0


def cmd_update(args) -> int:
    root = module_path("china-lawyer-analyst")
    entrypoint = root / "tools" / "check_update.py"
    if not entrypoint.exists():
        print_json(source_module_error("china-lawyer-analyst", "update", entrypoint))
        return 2
    add_python_paths(root)
    log_buffer = io.StringIO()
    with contextlib.redirect_stdout(log_buffer), contextlib.redirect_stderr(log_buffer):
        from tools.check_update import check_update

        result = check_update(args.keyword, args.current_version)
    logs = [line for line in log_buffer.getvalue().splitlines() if line.strip()]
    if args.include_logs:
        result["logs"] = logs
    print_json(result)
    return 0


def cmd_contract_types(args) -> int:
    try:
        rows = read_csv_rows("contract-review-pro", "data", "contract_types.csv")
    except FileNotFoundError as exc:
        print_json(source_file_error("contract-review-pro", "contract-types", Path(str(exc))))
        return 2
    print_json(
        {
            "module": "contract-review-pro",
            "count": len(rows),
            "contract_types": [
                {
                    "contract_type": row.get("contract_type"),
                    "category": row.get("category"),
                    "legal_basis": row.get("legal_basis"),
                }
                for row in rows
            ],
        }
    )
    return 0


def cmd_contract_guide(args) -> int:
    try:
        contract_rows = read_csv_rows("contract-review-pro", "data", "contract_types.csv")
    except FileNotFoundError as exc:
        print_json(source_file_error("contract-review-pro", "contract-guide", Path(str(exc))))
        return 2
    matches = [
        row
        for row in contract_rows
        if text_matches_contract(row.get("contract_type", ""), args.contract_type)
    ]
    if not matches:
        print_json(
            {
                "error": f"未找到合同类型: {args.contract_type}",
                "available_types": [row.get("contract_type") for row in contract_rows],
            }
        )
        return 2

    selected = matches[0]
    selected_type = selected.get("contract_type", "")
    selected_category = selected.get("category", "")

    try:
        checklist_rows = read_csv_rows("contract-review-pro", "data", "review_checklists.csv")
        risk_rows = read_csv_rows("contract-review-pro", "data", "risk_templates.csv")
        clause_rows = read_csv_rows("contract-review-pro", "data", "clause_standards.csv")
    except FileNotFoundError as exc:
        print_json(source_file_error("contract-review-pro", "contract-guide", Path(str(exc))))
        return 2

    checklists = [
        row
        for row in checklist_rows
        if "所有合同" in row.get("applicable_contracts", "")
        or text_matches_contract(row.get("applicable_contracts", ""), selected_type)
        or text_matches_contract(row.get("applicable_contracts", ""), selected_category)
    ]
    risks = [
        row
        for row in risk_rows
        if "通用" in row.get("contract_type", "")
        or text_matches_contract(row.get("contract_type", ""), selected_type)
    ]
    clauses = [
        row
        for row in clause_rows
        if "所有合同" in row.get("trigger_conditions", "")
        or text_matches_contract(row.get("contract_type", ""), selected_type)
    ]
    checklists.sort(
        key=lambda row: (
            contract_specificity(row.get("applicable_contracts", ""), selected_type, selected_category),
            row.get("gate_priority", ""),
        )
    )
    risks.sort(key=lambda row: contract_specificity(row.get("contract_type", ""), selected_type))
    clauses.sort(key=lambda row: contract_specificity(row.get("contract_type", ""), selected_type))

    print_json(
        {
            "module": "contract-review-pro",
            "contract_type": selected_type,
            "category": selected_category,
            "core": selected,
            "checklists": checklists[: args.limit],
            "risk_templates": risks[: args.limit],
            "clause_standards": clauses[: args.limit],
            "truncated": {
                "checklists": len(checklists) > args.limit,
                "risk_templates": len(risks) > args.limit,
                "clause_standards": len(clauses) > args.limit,
            },
        }
    )
    return 0


def parse_context(args) -> dict:
    context = {}
    if args.context_json:
        try:
            context.update(json.loads(args.context_json))
        except json.JSONDecodeError as exc:
            raise ValueError(f"Invalid --context-json: {exc}") from exc
    for key in ("party", "position", "history", "focus", "client_name"):
        value = getattr(args, key, None)
        if value:
            context[key] = value
    return context


def cmd_contract_review(args) -> int:
    if args.file:
        contract_path = Path(args.file).expanduser().resolve()
        if not contract_path.exists():
            print_json({"status": "error", "error": f"contract file not found: {contract_path}"})
            return 2
        contract_text = contract_path.read_text(encoding=args.encoding)
        contract_name = args.name or contract_path.stem
    else:
        contract_text = args.text
        contract_name = args.name or "contract-review"

    try:
        user_context = parse_context(args)
    except ValueError as exc:
        print_json({"status": "error", "error": str(exc)})
        return 2

    output_dir = Path(args.output_dir).expanduser() if args.output_dir else Path.cwd() / "contract-review-output"
    contract_root = module_path("contract-review-pro")
    entrypoint = contract_root / "main.py"
    if not entrypoint.exists():
        print_json(source_module_error("contract-review-pro", "contract-review", entrypoint))
        return 2
    try:
        result = review_contract(
            contract_root=contract_root,
            contract_text=contract_text,
            contract_name=contract_name,
            user_context=user_context,
            review_depth=args.depth,
            output_dir=output_dir,
        )
    except Exception as exc:
        print_json(
            {
                "status": "error",
                "module": "contract-review-pro",
                "error": str(exc),
            }
        )
        return 1

    if not args.include_raw:
        result.pop("raw_result", None)
    if not args.include_logs:
        result.pop("logs", None)
    print_json(result)
    return 0


def cmd_capabilities(args) -> int:
    capabilities = load_capabilities()
    if args.module:
        module_data = capabilities.get("modules", {}).get(args.module)
        if not module_data:
            print_json(
                {
                    "status": "error",
                    "error": f"unknown module: {args.module}",
                    "known_modules": sorted(capabilities.get("modules", {})),
                }
            )
            return 2
        print_json({"status": "ok", "module": args.module, "capability": module_data})
        return 0
    print_json({"status": "ok", "capabilities": capabilities})
    return 0


def _source_error(exc: Exception, provider: str) -> int:
    print_json(
        {
            "status": "error",
            "provider": provider,
            "error": str(exc),
        }
    )
    return 2


def cmd_source_status(args) -> int:
    if args.provider == "all":
        print_json(
            {
                "status": "ok",
                "providers": [connector.status() for connector in list_connectors()],
            }
        )
        return 0
    try:
        connector = get_connector(args.provider)
    except ValueError as exc:
        return _source_error(exc, args.provider)
    print_json({"status": "ok", "provider": args.provider, "source": connector.status()})
    return 0


def cmd_source_search_law(args) -> int:
    try:
        connector = get_connector(args.provider)
        hits = connector.search_law(args.query, jurisdiction=args.jurisdiction)
    except (ValueError, SourceUnavailable) as exc:
        return _source_error(exc, args.provider)
    print_json(
        {
            "status": "ok",
            "provider": args.provider,
            "query": args.query,
            "jurisdiction": args.jurisdiction,
            "hits": [hit.to_dict() for hit in hits],
        }
    )
    return 0


def cmd_source_get_article(args) -> int:
    try:
        connector = get_connector(args.provider)
        hit = connector.get_article(args.law_title, args.article)
    except (ValueError, SourceUnavailable) as exc:
        return _source_error(exc, args.provider)
    print_json(
        {
            "status": "ok",
            "provider": args.provider,
            "law_title": args.law_title,
            "article": args.article,
            "hit": hit.to_dict(),
        }
    )
    return 0


def cmd_source_verify_citation(args) -> int:
    try:
        connector = get_connector(args.provider)
        check = connector.verify_citation(args.citation)
    except (ValueError, SourceUnavailable) as exc:
        return _source_error(exc, args.provider)
    print_json(
        {
            "status": "ok",
            "provider": args.provider,
            "citation": args.citation,
            "check": check.to_dict(),
        }
    )
    return 0


def cmd_source_search_case(args) -> int:
    try:
        connector = get_connector(args.provider)
        hits = connector.search_case(args.query, court=args.court)
    except (ValueError, SourceUnavailable) as exc:
        return _source_error(exc, args.provider)
    print_json(
        {
            "status": "ok",
            "provider": args.provider,
            "query": args.query,
            "court": args.court,
            "hits": [hit.to_dict() for hit in hits],
        }
    )
    return 0


def cmd_source_modules(args) -> int:
    exit_code, payload = source_modules.run_command(
        suite_root(),
        args.source_module_command,
        args.modules,
        dry_run=getattr(args, "dry_run", False),
    )
    print_json(payload)
    return exit_code


def check_import(module_name: str) -> dict:
    try:
        __import__(module_name)
    except Exception as exc:
        return {"module": module_name, "ok": False, "error": str(exc)}
    return {"module": module_name, "ok": True}


def cmd_doctor(args) -> int:
    root = suite_root()
    module_checks = {
        name: {
            "path": str(module_path(name)),
            "exists": module_path(name).exists(),
            "runtime": meta["runtime"],
        }
        for name, meta in MODULES.items()
    }
    optional_key_files = {
        "case_types_db": module_path("china-lawyer-analyst") / "data" / "case_types.db",
        "contract_types_csv": module_path("contract-review-pro") / "data" / "contract_types.csv",
    }
    required_key_files = {
        "capabilities_json": root / "references" / "capabilities.json",
        "third_party_sources": root / "THIRD_PARTY_SOURCES.md",
        "skill_entrypoint": root / "SKILL.md",
        "license": root / "LICENSE",
        "notice": root / "NOTICE",
        "legal_source_integration": root / "docs" / "legal-source-integration.md",
    }
    dependency_checks = [
        check_import(name)
        for name in ("requests", "bs4", "lxml", "yaml", "dateutil", "colorlog", "pandas")
    ]
    missing_modules = [name for name, check in module_checks.items() if not check["exists"]]
    missing_optional_files = [name for name, path in optional_key_files.items() if not path.exists()]
    missing_required_files = [name for name, path in required_key_files.items() if not path.exists()]
    missing_dependencies = [item["module"] for item in dependency_checks if not item["ok"]]
    warnings = []
    if not (root / ".git").exists():
        warnings.append("No .git directory found; initialize Git before publishing.")
    if missing_modules:
        warnings.append("Optional source modules not installed: " + ", ".join(missing_modules))
    if missing_optional_files:
        warnings.append("Optional source module files missing: " + ", ".join(missing_optional_files))
    if not (root / "LICENSE").exists() and not (root / "LICENSE.md").exists():
        warnings.append("No top-level LICENSE found; choose a project license before public release.")
    if missing_dependencies:
        warnings.append("Missing optional/runtime dependencies: " + ", ".join(missing_dependencies))

    status = "ok"
    if missing_required_files:
        status = "error"
    elif warnings:
        status = "warning"

    print_json(
        {
            "status": status,
            "version": __version__,
            "suite_root": str(root),
            "modules": module_checks,
            "key_files": {
                **{
                    name: {"path": str(path), "exists": path.exists(), "required": True}
                    for name, path in required_key_files.items()
                },
                **{
                    name: {"path": str(path), "exists": path.exists(), "required": False}
                    for name, path in optional_key_files.items()
                },
            },
            "source_connectors": [connector.status() for connector in list_connectors()],
            "dependencies": dependency_checks,
            "warnings": warnings,
        }
    )
    return 0 if status in {"ok", "warning"} else 2


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="China Legal All-in-One")
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    sub = parser.add_subparsers(dest="command", required=True)

    list_parser = sub.add_parser("list", help="List available modules")
    list_parser.set_defaults(func=cmd_list)

    route_parser = sub.add_parser("route", help="Route a task to modules")
    route_parser.add_argument("text")
    route_parser.set_defaults(func=cmd_route)

    paths_parser = sub.add_parser("paths", help="Show module path")
    paths_parser.add_argument("module", choices=sorted(MODULES))
    paths_parser.set_defaults(func=cmd_paths)

    identify = sub.add_parser("identify", help="Delegate case identification")
    identify.add_argument("text")
    identify.add_argument("--top-k", type=int, default=3)
    identify.set_defaults(func=cmd_identify)

    checklist = sub.add_parser("checklist", help="Delegate checklist generation")
    checklist.add_argument("--case-id", type=int, required=True)
    checklist.add_argument("--role", default="neutral", choices=CHECKLIST_ROLES)
    checklist.add_argument("--format", choices=["json", "markdown"], default="json")
    checklist.set_defaults(func=cmd_checklist)

    update = sub.add_parser("update", help="Delegate legal update check")
    update.add_argument("keyword")
    update.add_argument("current_version", nargs="?")
    update.add_argument("--include-logs", action="store_true", help="Include captured upstream logs")
    update.set_defaults(func=cmd_update)

    contract_types = sub.add_parser("contract-types", help="List supported contract-review types")
    contract_types.set_defaults(func=cmd_contract_types)

    contract_guide = sub.add_parser(
        "contract-guide",
        help="Show contract-review guide data for a supported contract type",
    )
    contract_guide.add_argument("contract_type")
    contract_guide.add_argument("--limit", type=int, default=20)
    contract_guide.set_defaults(func=cmd_contract_guide)

    contract_review = sub.add_parser(
        "contract-review",
        help="Run full contract-review-pro Markdown review workflow",
    )
    input_group = contract_review.add_mutually_exclusive_group(required=True)
    input_group.add_argument("--file", help="Path to a UTF-8 text contract file")
    input_group.add_argument("--text", help="Contract text to review")
    contract_review.add_argument("--name", help="Contract name used in generated files")
    contract_review.add_argument("--depth", choices=["quick", "standard", "deep"], default="standard")
    contract_review.add_argument("--output-dir", help="Directory for generated review files")
    contract_review.add_argument("--encoding", default="utf-8", help="Encoding for --file input")
    contract_review.add_argument("--party", help="User-side party identity")
    contract_review.add_argument("--position", help="Negotiation position or market role")
    contract_review.add_argument("--history", help="Cooperation background")
    contract_review.add_argument("--focus", help="Review focus")
    contract_review.add_argument("--client-name", help="Client name for context metadata")
    contract_review.add_argument("--context-json", help="Additional user context as a JSON object")
    contract_review.add_argument("--include-raw", action="store_true", help="Include raw upstream result")
    contract_review.add_argument("--include-logs", action="store_true", help="Include captured upstream logs")
    contract_review.set_defaults(func=cmd_contract_review)

    capabilities = sub.add_parser("capabilities", help="Show module capability metadata")
    capabilities.add_argument("module", nargs="?", choices=sorted(MODULES))
    capabilities.set_defaults(func=cmd_capabilities)

    source = sub.add_parser("source", help="Inspect and use legal-source connectors")
    source_sub = source.add_subparsers(dest="source_command", required=True)

    source_status = source_sub.add_parser("status", help="Show legal-source connector status")
    source_status.add_argument("--provider", default="all", help="official, pkulaw, or all")
    source_status.set_defaults(func=cmd_source_status)

    source_search_law = source_sub.add_parser("search-law", help="Search or prepare law-source verification")
    source_search_law.add_argument("query")
    source_search_law.add_argument("--provider", default="official", help="official or pkulaw")
    source_search_law.add_argument("--jurisdiction", help="Jurisdiction or locality hint")
    source_search_law.set_defaults(func=cmd_source_search_law)

    source_get_article = source_sub.add_parser("get-article", help="Prepare or perform article lookup")
    source_get_article.add_argument("law_title")
    source_get_article.add_argument("article")
    source_get_article.add_argument("--provider", default="official", help="official or pkulaw")
    source_get_article.set_defaults(func=cmd_source_get_article)

    source_verify = source_sub.add_parser("verify-citation", help="Verify or prepare citation verification")
    source_verify.add_argument("citation")
    source_verify.add_argument("--provider", default="official", help="official or pkulaw")
    source_verify.set_defaults(func=cmd_source_verify_citation)

    source_search_case = source_sub.add_parser("search-case", help="Search or prepare case-source verification")
    source_search_case.add_argument("query")
    source_search_case.add_argument("--provider", default="official", help="official or pkulaw")
    source_search_case.add_argument("--court", help="Court hint")
    source_search_case.set_defaults(func=cmd_source_search_case)

    source_modules_parser = sub.add_parser(
        "source-modules",
        help="Inspect or set up optional upstream source repositories",
    )
    source_modules_sub = source_modules_parser.add_subparsers(dest="source_module_command", required=True)

    source_modules_status = source_modules_sub.add_parser("status", help="Show local source module status")
    source_modules_status.add_argument("modules", nargs="*", default=["all"], help="Module names or all")
    source_modules_status.set_defaults(func=cmd_source_modules)

    source_modules_fetch = source_modules_sub.add_parser("fetch", help="Clone missing source modules")
    source_modules_fetch.add_argument("modules", nargs="*", default=["all"], help="Module names or all")
    source_modules_fetch.add_argument("--dry-run", action="store_true")
    source_modules_fetch.set_defaults(func=cmd_source_modules)

    source_modules_submodule = source_modules_sub.add_parser(
        "submodule",
        help="Add missing source modules as Git submodules",
    )
    source_modules_submodule.add_argument("modules", nargs="*", default=["all"], help="Module names or all")
    source_modules_submodule.add_argument("--dry-run", action="store_true")
    source_modules_submodule.set_defaults(func=cmd_source_modules)

    doctor = sub.add_parser("doctor", help="Check repository, source modules, and dependencies")
    doctor.set_defaults(func=cmd_doctor)

    return parser


def main() -> int:
    configure_output()
    args = build_parser().parse_args()
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
