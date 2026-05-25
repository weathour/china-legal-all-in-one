import argparse
import contextlib
import io
import json
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest import mock


ROOT = Path(__file__).resolve().parents[1]
os.environ["CHINA_LEGAL_SUITE_ROOT"] = str(ROOT)
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

import china_legal_all_in_one.cli as router


def source_module_has_contents(module: str) -> bool:
    path = ROOT / "source-repos" / module
    return path.exists() and any(path.iterdir())


def source_module_file(module: str, *parts: str) -> Path:
    return ROOT / "source-repos" / module / Path(*parts)


class RouterTests(unittest.TestCase):
    def test_equity_transfer_contract_routes_to_contract_review(self):
        routes = router.route_text("股权转让合同")

        self.assertEqual(routes[0]["module"], "contract-review-pro")
        self.assertEqual(routes[0]["runtime"], "primary-for-contract-review")
        self.assertIn("股权转让", routes[0]["matched_keywords"])

    def test_litigation_query_keeps_analysis_core_first(self):
        routes = router.route_text("建设工程施工合同纠纷的一审代理意见")
        modules = [route["module"] for route in routes]

        self.assertEqual(modules[0], "china-lawyer-analyst")
        self.assertIn("excellent-judgment-doc-skill", modules)

    def test_checklist_parser_rejects_invalid_role(self):
        parser = router.build_parser()

        with contextlib.redirect_stderr(io.StringIO()):
            with self.assertRaises(SystemExit):
                parser.parse_args(["checklist", "--case-id", "7", "--role", "badrole"])

    def test_contract_guide_reads_contract_review_data(self):
        args = argparse.Namespace(contract_type="股权转让", limit=2)
        output = io.StringIO()

        with contextlib.redirect_stdout(output):
            exit_code = router.cmd_contract_guide(args)

        payload = json.loads(output.getvalue())
        if not source_module_file("contract-review-pro", "data", "contract_types.csv").exists():
            self.assertEqual(exit_code, 2)
            self.assertEqual(payload["status"], "error")
            self.assertEqual(payload["module"], "contract-review-pro")
            self.assertIn("source-modules fetch contract-review-pro", payload["hint"])
            return

        self.assertEqual(exit_code, 0)
        self.assertEqual(payload["module"], "contract-review-pro")
        self.assertEqual(payload["contract_type"], "股权转让合同")
        self.assertLessEqual(len(payload["risk_templates"]), 2)
        self.assertEqual(payload["clause_standards"][0]["contract_type"], "股权转让合同")

    def test_capabilities_metadata_is_available(self):
        capabilities = router.load_capabilities()

        self.assertEqual(capabilities["schema_version"], "0.1")
        self.assertIn("planned_source_connectors", capabilities)
        self.assertEqual(
            capabilities["modules"]["china-lawyer-analyst"]["capability_level"],
            "runtime",
        )

    def test_source_status_reports_optional_connectors(self):
        args = argparse.Namespace(provider="all")
        output = io.StringIO()

        with contextlib.redirect_stdout(output):
            exit_code = router.cmd_source_status(args)

        payload = json.loads(output.getvalue())
        providers = {item["provider"]: item for item in payload["providers"]}
        self.assertEqual(exit_code, 0)
        self.assertEqual(payload["status"], "ok")
        self.assertIn("official", providers)
        self.assertIn("pkulaw", providers)
        self.assertIn(providers["pkulaw"]["status"], {"configured", "missing-token", "missing-cli"})

    def test_official_source_verify_citation_returns_manual_review_record(self):
        args = argparse.Namespace(provider="official", citation="民法典第一千二百五十八条")
        output = io.StringIO()

        with contextlib.redirect_stdout(output):
            exit_code = router.cmd_source_verify_citation(args)

        payload = json.loads(output.getvalue())
        self.assertEqual(exit_code, 0)
        self.assertEqual(payload["status"], "ok")
        self.assertEqual(payload["check"]["status"], "manual_review_needed")
        self.assertEqual(payload["check"]["authority_tier"], "official-public")

    def test_unconfigured_pkulaw_returns_structured_error(self):
        args = argparse.Namespace(provider="pkulaw", citation="民法典第一千二百五十八条")
        output = io.StringIO()

        with mock.patch.dict(os.environ, {"PKULAW_MCP_TOKEN": "", "PKULAW_TOKEN": ""}, clear=False):
            with mock.patch("china_legal_all_in_one.sources.pkulaw.shutil.which", return_value=None):
                with contextlib.redirect_stdout(output):
                    exit_code = router.cmd_source_verify_citation(args)

        payload = json.loads(output.getvalue())
        self.assertEqual(exit_code, 2)
        self.assertEqual(payload["status"], "error")
        self.assertEqual(payload["provider"], "pkulaw")

    def test_source_modules_status_uses_manifest(self):
        args = argparse.Namespace(source_module_command="status", modules=["china-lawyer-analyst"])
        output = io.StringIO()

        with contextlib.redirect_stdout(output):
            exit_code = router.cmd_source_modules(args)

        payload = json.loads(output.getvalue())
        self.assertEqual(exit_code, 0)
        self.assertEqual(payload["status"], "ok")
        self.assertIn("china-lawyer-analyst", payload["modules"])
        self.assertIsInstance(payload["modules"]["china-lawyer-analyst"]["exists"], bool)

    def test_source_modules_fetch_dry_run_skips_existing_without_network(self):
        args = argparse.Namespace(
            source_module_command="fetch",
            modules=["china-lawyer-analyst"],
            dry_run=True,
        )
        output = io.StringIO()

        with contextlib.redirect_stdout(output):
            exit_code = router.cmd_source_modules(args)

        payload = json.loads(output.getvalue())
        self.assertEqual(exit_code, 0)
        self.assertEqual(payload["status"], "ok")
        self.assertEqual(payload["mode"], "fetch")
        expected = "skipped-existing" if source_module_has_contents("china-lawyer-analyst") else "dry-run"
        self.assertEqual(payload["results"]["china-lawyer-analyst"]["status"], expected)

    def test_doctor_reports_repository_warning_without_failing(self):
        args = argparse.Namespace()
        output = io.StringIO()

        with contextlib.redirect_stdout(output):
            exit_code = router.cmd_doctor(args)

        payload = json.loads(output.getvalue())
        self.assertEqual(exit_code, 0)
        self.assertIn(payload["status"], {"ok", "warning"})
        self.assertIsInstance(payload["modules"]["china-lawyer-analyst"]["exists"], bool)

    def test_contract_review_generates_markdown_outputs(self):
        contract_text = (
            "股权转让合同\n"
            "甲方将其持有的目标公司10%股权转让给乙方，转让价款100万元。\n"
            "双方应于签署后30日内办理工商变更。违约方承担违约责任。"
        )
        with tempfile.TemporaryDirectory() as temp_dir:
            args = argparse.Namespace(
                file=None,
                text=contract_text,
                name="测试股权转让合同",
                depth="standard",
                output_dir=temp_dir,
                encoding="utf-8",
                party="受让方",
                position=None,
                history=None,
                focus="股权瑕疵、优先购买权",
                client_name=None,
                context_json=None,
                include_raw=False,
                include_logs=False,
            )
            output = io.StringIO()

            with contextlib.redirect_stdout(output):
                exit_code = router.cmd_contract_review(args)

            payload = json.loads(output.getvalue())
            if not source_module_file("contract-review-pro", "main.py").exists():
                self.assertEqual(exit_code, 2)
                self.assertEqual(payload["status"], "error")
                self.assertEqual(payload["module"], "contract-review-pro")
                self.assertIn("source-modules fetch contract-review-pro", payload["hint"])
                return

            self.assertEqual(exit_code, 0, output.getvalue())
            self.assertEqual(payload["status"], "ok")
            self.assertEqual(payload["module"], "contract-review-pro")
            self.assertIn(payload["identified_type"], {"股权转让合同", "未知"})
            self.assertTrue(Path(payload["files"]["opinion"]).exists())
            self.assertTrue(Path(payload["files"]["annotated"]).exists())
            self.assertNotIn("raw_result", payload)


if __name__ == "__main__":
    unittest.main()
