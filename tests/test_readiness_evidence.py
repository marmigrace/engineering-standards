"""Synthetic handovers exercise consistency only. No approvals or live checks."""
import json
import sys
import tempfile
import unittest
from datetime import date, timedelta
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import readiness_evidence as evidence
import workspace_doctor
import run_evals


class ReadinessTests(unittest.TestCase):
    def write(self, name, data):
        path = self.root / name
        path.write_text(json.dumps(data), encoding="utf-8")
        return {"path": name, "digest": evidence.sha(path.read_bytes())}

    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.path = self.root / "index.json"
        self.subject = {"name": "azure-skills", "revision": "a" * 40, "digest": "sha256:" + "b" * 64}
        scope = dict(subject=self.subject, target="codex", environment="test", client="1.0", date=date.today().isoformat())
        with patch.object(workspace_doctor.shutil, "which", return_value="/example"):
            self.inventory = workspace_doctor.collect(self.root, min_free_gib=0)
        self.inventory.update(scope, release="2026.12", source_head="a" * 40)
        self.observed = dict(scope, schema="core-observations/1", checks={
            key: dict(result="PASS", method="manual", detail="Synthetic observation for " + key)
            for key in workspace_doctor.MANUAL["core"]})
        self.owner = dict(scope, schema="core-decision/1", decision="approved", approval_ref="synthetic-example")
        self.index = dict(scope, schema="core-evidence/1")
        self.bind()

    def bind(self):
        self.observed["inventory"] = self.write("inventory.json", self.inventory)
        self.owner["observations"] = self.write("observed.json", self.observed)
        self.index["decision"] = self.write("decision.json", self.owner)

    def assess(self):
        self.write(self.path.name, self.index)
        return evidence.assess(self.path, self.subject, "2026.12")

    def test_core_only_with_optional_results(self):
        result = self.assess()
        self.assertTrue(result["ready"], result)
        self.assertEqual(result["checks"][-1]["result"], "NOT RUN")
        self.index["evaluation"] = {"result": "N/A", "reason": "No assistant in scope"}
        self.assertEqual(self.assess()["checks"][-1]["result"], "N/A")
        self.index["evaluation"] = self.write("eval.json", self.report("bad"))
        result = self.assess()
        self.assertTrue(result["ready"])
        self.assertEqual(result["checks"][-1]["result"], "FAIL")
        self.index["target"] = "other"
        self.assertFalse(self.assess()["ready"])

    def report(self, variant):
        base = Path(__file__).resolve().parents[1] / "templates/evals"
        sp, op = base / "agent-suite.toml", base / f"fake-outputs-{variant}.json"
        suite, outputs = run_evals.load_suite(sp), run_evals.load_outputs(op)
        report = run_evals.receipt(sp, suite, op, outputs, *run_evals.evaluate(suite, outputs))
        report["outputs"]["config"].update(target="codex", client_version="1.0", environment="test")
        return report

    def test_contradictory_optional_report(self):
        report = self.report("bad")
        config = report["outputs"]["config"]
        with patch.dict(config, environment="other"):
            self.index["evaluation"] = self.write("eval.json", report)
            self.assertFalse(self.assess()["ready"])
        report["result"] = "pass"
        for blockers in (report["blocking"], []):
            report["blocking"] = blockers
            self.index["evaluation"] = self.write("eval.json", report)
            self.assertFalse(self.assess()["ready"])

    def test_report_must_match_run_counts(self):
        report = self.report("fixed")
        self.index["evaluation"] = self.write("eval.json", report)
        self.assertTrue(self.assess()["ready"])
        case = report["cases"][0]
        self.assertEqual(case["status"], "PASS")
        for change in ({"runs": 0, "passed": 0, "pass_at_k": False, "pass_hat_k": False},
                       {"runs": 2, "passed": 2, "pass_hat_k": False},
                       {"k": 1, "runs": 1, "passed": 1}, {"k": 0}, {"passed": True}, {"passed": 4},
                       {"passed": 2, "failures": [["miss"]]},
                       {"gate": "other"}, {"failures": [["miss"]]}, {"pass_hat_k": False}):
            with self.subTest(change=change), patch.dict(case, change):
                self.index["evaluation"] = self.write("eval.json", report)
                self.assertFalse(self.assess()["ready"])

    def test_report_respects_each_runner_gate(self):
        base = Path(__file__).resolve().parents[1] / "templates/evals"
        sp, op = base / "agent-suite.toml", base / "fake-outputs-fixed.json"
        suite, outputs = run_evals.load_suite(sp), run_evals.load_outputs(op)
        outputs["config"].update(target="codex", client_version="1.0", environment="test")
        case = suite["case"][0]
        trials = outputs["runs"][case["id"]]
        trials[0] = {"output": "", "tools": []}
        for gate, status in (("pass@k", "PASS"), ("none", "FAIL"), ("pass^k", "FAIL")):
            with self.subTest(gate=gate):
                case["gate"] = gate
                report = run_evals.receipt(sp, suite, op, outputs, *run_evals.evaluate(suite, outputs))
                self.assertEqual(report["cases"][0]["status"], status)
                self.index["evaluation"] = self.write("eval.json", report)
                self.assertTrue(self.assess()["ready"])
        trials.pop()
        report = run_evals.receipt(sp, suite, op, outputs, *run_evals.evaluate(suite, outputs))
        self.assertEqual(report["cases"][0]["status"], "NOT RUN")
        self.index["evaluation"] = self.write("eval.json", report)
        self.assertTrue(self.assess()["ready"])

    def test_artifact_hash_and_parse_share_bytes(self):
        path = self.root / "test.json"
        ref = self.write(path.name, {"schema": "example", "result": "FAIL"})
        path.write_text('{"schema":"example","result":"PASS"}')
        original = Path.open

        def replace_on_second_open(file, *args, **kwargs):
            if opened.call_count > 1:
                with original(file, "w") as stream:
                    json.dump({"schema": "example", "result": "FAIL"}, stream)
            return original(file, *args, **kwargs)

        with patch.object(Path, "open", autospec=True, side_effect=replace_on_second_open) as opened:
            with self.assertRaisesRegex(ValueError, "Digest mismatch"):
                evidence.artifact(self.root, ref, "example")
            self.assertEqual(opened.call_count, 1)

    def test_verified_json_preserves_bytes_and_rejects_duplicate_keys(self):
        path = self.root / "test.json"
        raw = b'{\r\n"schema":"example","result":"PASS"\r\n}'
        path.write_bytes(raw)
        ref = dict(path=path.name, digest=evidence.sha(raw))
        self.assertEqual(evidence.artifact(self.root, ref, "example")["result"], "PASS")
        path.write_bytes(b'{"schema":"example","case":{"result":"FAIL","result":"PASS"}}')
        ref["digest"] = evidence.sha(path.read_bytes())
        with self.assertRaisesRegex(ValueError, "Duplicate JSON key"):
            evidence.artifact(self.root, ref, "example")

    def test_missing_stale_or_relabelled(self):
        self.assertFalse(evidence.assess(self.path, self.subject, "2026.12")["ready"])
        for key, value in (("decision", None), ("subject", dict(self.subject, revision="c" * 40)),
                           ("client", ""), ("environment", "other"), ("ready", True)):
            with self.subTest(key=key), patch.dict(self.index, {key: value}):
                self.assertFalse(self.assess()["ready"])
        for delta in (-1, 1):
            for record in (self.index, self.owner, self.observed):
                record["date"] = (date.today() + timedelta(days=delta)).isoformat()
            self.bind()
            self.assertFalse(self.assess()["ready"])

    def test_manual_evidence_and_owner_are_separate(self):
        checks = self.observed["checks"]
        for status in ("NOT RUN", "BLOCKED", "N/A", "FAIL"):
            with self.subTest(status=status), patch.dict(checks["rebuild-recovery"], result=status):
                self.bind()
                self.assertFalse(self.assess()["ready"])
        for change in ({"approval_ref": " "}, {"decision": "pending"}, {"environment": "other"}):
            with patch.dict(self.owner, change):
                self.bind()
                self.assertFalse(self.assess()["ready"])
        gate = checks.pop("approved-installation")
        self.bind()
        self.assertFalse(self.assess()["ready"])
        checks["approved-installation"] = gate
        checks["unknown"] = gate
        self.bind()
        self.assertFalse(self.assess()["ready"])

    def test_inventory_scope_survives_rebinding(self):
        for change in ({"date": "2020-12-01"}, {"target": "other"}, {"client": "other"},
                       {"environment": "other"}, {"revision": "x"}, {"release": "other"}, {"subject": {}}):
            with self.subTest(change=change), patch.dict(self.inventory, change):
                self.bind()
                self.assertFalse(self.assess()["ready"])

    def test_do_not_trust_inventory_summary(self):
        for change in ({"status": "FAIL"}, {"required": False}, {"id": "unknown"}, {"manual": True}):
            with patch.dict(self.inventory["checks"][0], change):
                self.bind()
                self.assertFalse(self.assess()["ready"])

    def test_invalid_evidence_cannot_supply_new_requirements_or_override_results(self):
        for record, change in ((self.owner, {"required": False}), (self.observed, {"ready": True}),
                               (self.observed["checks"]["rebuild-recovery"], {"method": ""}),
                               (self.observed["checks"]["repository-authentication"], {"required": False})):
            with patch.dict(record, change):
                self.bind()
                self.assertFalse(self.assess()["ready"])
        self.bind()
        self.index["evaluation"] = {"result": "NOT RUN", "reason": ""}
        self.assertFalse(self.assess()["ready"])
        del self.index["evaluation"]
        self.assertTrue(self.assess()["ready"])
        self.path.write_text('{"schema":"x",' + json.dumps(self.index)[1:], encoding="utf-8")
        self.assertFalse(evidence.assess(self.path, self.subject, "2026.12")["ready"])

    def test_artifacts_are_bound_and_local(self):
        for file in ("decision.json", "inventory.json", "observed.json"):
            path = self.root / file
            path.write_bytes(path.read_bytes() + b" ")
            self.assertFalse(self.assess()["ready"])
            self.bind()
        (self.root / "link").symlink_to(self.root / "decision.json")
        for name in ("link", "../decision.json", str(self.root / "decision.json"), "missing"):
            self.index["decision"]["path"] = name
            self.assertFalse(self.assess()["ready"])
