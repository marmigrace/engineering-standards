"""Verify a point-in-time core workspace handover, never deployment or skill approval."""
import json
from datetime import date

import workspace_doctor
from run_evals import GATES, whole
from external_skills import OID, read_json, relative, sha

CORE = workspace_doctor.MANUAL["core"]
INVENTORY = {"workspace-directory", "free-storage", "python-runtime",
             *("tool-" + name for name in workspace_doctor.PROFILES["core"])}


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def text(value):
    return isinstance(value, str) and bool(value.strip())


def artifact(root, ref, schema):
    """Only adjacent files. No directory traversal or symlink indirection."""
    require(set(ref) == {"path", "digest"}, "Expected evidence path and digest")
    name = relative(ref["path"])
    path = root / name
    require("/" not in name and not path.is_symlink() and path.is_file(), "Unsafe or missing " + schema)
    raw = path.read_bytes()
    require(sha(raw) == ref["digest"], "Digest mismatch for " + schema)

    def unique(pairs):
        fields = dict(pairs)
        require(len(fields) == len(pairs), "Duplicate JSON key")
        return fields

    data = json.loads(raw.decode("utf-8"), object_pairs_hook=unique)
    require(isinstance(data, dict), "Expected JSON object")
    require(data["schema"] == schema, "Expected " + schema)
    return data


def inventory_ok(report, scope, release):
    """Adapt the core-only workspace doctor. Manual results come from separate observations."""
    require(report["release"] == release and OID.fullmatch(report["source_head"]), "Missing capture provenance")
    require(set(report) == set(scope) | {"schema", "profiles", "checks", "inventory_ready", "ready",
                                         "release", "source_head"}
            and all(report[k] == v for k, v in scope.items()), "Stale or mismatched inventory")
    require(report["profiles"] == ["core"], "Expected only the core profile")
    rows = {row["id"]: row for row in report["checks"]}
    require(len(rows) == len(report["checks"]), "Duplicate inventory check")
    required = {key for key, row in rows.items() if row["required"] is not False}
    require(required == INVENTORY.union(CORE), "Missing or unknown required inventory check")
    for key in required:
        row = rows[key]
        require(row["required"] is True and row["manual"] is (key in CORE), "Invalid inventory flags")
        require(row["status"] == ("NOT RUN" if key in CORE else "PASS"), "Unexpected inventory result for " + key)
    require(report["inventory_ready"] is True and report["ready"] is False, "Inconsistent inventory")


def check(key, result, method, ref, limitations, required=True):
    return dict(id=key, result=result, method=method, evidence=ref, required=required,
                applicable=result != "N/A", limitations=limitations)


def validate_case(case):
    """Reconcile an eval-result/1 case with the counts emitted by run_evals.evaluate."""
    k, runs, passed = case["k"], case["runs"], case["passed"]
    gate = case["gate"]
    require(all(whole(n) for n in (k, runs, passed)) and k > 0 and 0 <= passed <= runs <= k,
            "Invalid evaluation run counts")
    require(gate in GATES and isinstance(case["holdout"], bool) and isinstance(case["offline"], bool),
            "Invalid evaluation gate or case flags")
    require(isinstance(case["failures"], list) and len(case["failures"]) == runs - passed,
            "Inconsistent evaluation failures")
    # The runner omits both flags when no trials ran.
    if runs or "pass_at_k" in case or "pass_hat_k" in case:
        require(case["pass_at_k"] is (passed > 0) and case["pass_hat_k"] is (passed == k),
                "Inconsistent evaluation pass flags")
    expected = "NOT RUN"
    if runs == k:
        success = passed > 0 if gate == "pass@k" else passed == k
        expected = "PASS" if success else "FAIL"
    require(case["status"] == expected, "Inconsistent evaluation case status")


def evaluation(root, ref, scope):
    if "result" in ref:
        require(set(ref) == {"result", "reason"} and ref["result"] in ("N/A", "NOT RUN")
                and text(ref["reason"]), "Explain optional checks")
        return check("evaluation", ref["result"], "eval-result/1", None, ref["reason"], False)
    report = artifact(root, ref, "eval-result/1")
    config = report["outputs"]["config"]
    require(report["date"] == scope["date"] and config["target"] == scope["target"]
            and config["client_version"] == scope["client"]
            and config.get("environment", scope["environment"]) == scope["environment"], "Evaluation scope mismatch")
    cases = report["cases"]
    require(cases and len({c["id"] for c in cases}) == len(cases), "Missing or duplicate cases")
    for case in cases:
        validate_case(case)
    require(len({case["k"] for case in cases}) == 1, "Inconsistent suite trial count")
    blockers = [c["id"] for c in cases if c["gate"] != "none" and not c["holdout"]
                and (c["offline"] or c["runs"]) and c["status"] != "PASS"]
    require(report["blocking"] == blockers, "Inconsistent mandatory evaluation results")
    for holdout in (False, True):
        rows = [c for c in cases if c["holdout"] is holdout]
        summary = report["summary"]["holdout"] if holdout else report["summary"]
        require(summary["cases"] == len(rows) and all(
            summary[key] == sum(c["status"] == status for c in rows)
            for key, status in (("pass", "PASS"), ("fail", "FAIL"), ("not_run", "NOT RUN"))),
            "Inconsistent evaluation counts")
    require(isinstance(report["blocking"], list) and text(report["suite"]["subject"])
            and report["result"] == ("fail" if report["blocking"] else "pass"), "Invalid evaluation")
    return check("evaluation", report["result"].upper(), "eval-result/1", ref,
                 "Reported score only for " + report["suite"]["subject"] + ". No execution or release proof.", False)


def assess(path, subject, release):
    """Subject is supplied by the release verifier. Fail closed on malformed or incomplete evidence."""
    checks = []
    output = dict(schema="core-readiness/1", scope="core workspace only", subject=subject,
                  date=date.today().isoformat(), freshness="same day", checks=checks,
                  ready=False, result="BLOCKED", approval_ref=None)
    try:
        require(not path.is_symlink() and path.is_file(), "Missing or unsafe evidence index")
        index = read_json(path)
        fields = {"subject", "date", "target", "environment", "client"}
        require(index["schema"] == "core-evidence/1" and set(index) <= fields | {"schema", "decision", "evaluation"},
                "Invalid evidence index")
        require(index["subject"] == subject and index["date"] == output["date"], "Wrong release or stale evidence")
        scope = {key: index[key] for key in fields}
        require(all(text(scope[k]) for k in ("target", "environment", "client")), "Incomplete target identity")
        output.update(scope)
        decision = artifact(path.parent, index["decision"], "core-decision/1")
        observed = artifact(path.parent, decision["observations"], "core-observations/1")
        require(set(decision) == fields | {"schema", "decision", "approval_ref", "observations"}
                and set(observed) == fields | {"schema", "inventory", "checks"}, "Unknown or missing evidence fields")
        for record in (decision, observed):
            require(all(record[key] == value for key, value in scope.items()), "Evidence scope mismatch")
        inventory_ok(artifact(path.parent, observed["inventory"], "workspace-doctor/1"), scope, release)
        checks.append(check("inventory", "PASS", "workspace-doctor/1", observed["inventory"], "Presence only"))
        require(set(observed["checks"]) == set(CORE), "Missing or unknown manual check")
        for key in CORE:
            row = observed["checks"][key]
            require(set(row) == {"result", "method", "detail"} and text(row["method"]) and text(row["detail"])
                    and row["result"] in ("PASS", "FAIL", "BLOCKED", "NOT RUN", "N/A"), "Invalid " + key)
            checks.append(check(key, row["result"], row["method"], decision["observations"], row["detail"]))
        require(text(decision["approval_ref"]) and decision["decision"] in ("approved", "declined"),
                "Missing owner decision or reference")
        output["approval_ref"] = decision["approval_ref"]
        checks.append(check("owner-decision", "PASS" if decision["decision"] == "approved" else "FAIL",
                            "core-decision/1", index["decision"], "Recorded decision only. Verify authority separately."))
        optional = index.get("evaluation", {"result": "NOT RUN", "reason": "No evaluation supplied"})
        checks.append(evaluation(path.parent, optional, scope))
        output["ready"] = all(row["result"] == "PASS" for row in checks if row["required"])
        output["result"] = "PASS" if output["ready"] else "BLOCKED"
    except (ValueError, KeyError, TypeError, AttributeError, OSError, RecursionError) as error:
        output["reason"] = f"Invalid readiness evidence: {error}"
    return output
