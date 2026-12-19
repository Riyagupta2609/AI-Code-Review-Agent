'''Run three end-to-end samples through the existing review orchestrator.

Usage:
    python -m tests.evaluate_review_samples
'''
from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path

from agents.orchestrator import CodeReviewOrchestrator


ROOT = Path(__file__).resolve().parents[1]
RESULTS_PATH = ROOT / "tests" / "milestone4_sample_results.json"
MARKDOWN_PATH = ROOT / "documentations" / "Milestone_4_Sample_Evaluation.md"

SAMPLES = [
    {
        "name": "Python vulnerable sample",
        "language": "Python",
        "filename": "sample_vulnerable.py",
        "code": '''import sqlite3

api_key = "demo-secret-value"

def get_user(username):
    query = "SELECT * FROM users WHERE name = '" + username + "'"
    print(query)
    return query
''',
        "expected": {"Hardcoded Secret", "SQL Injection", "Debug Statement"},
    },
    {
        "name": "Java vulnerable sample",
        "language": "Java",
        "filename": "UserService.java",
        "code": '''class UserService {
    String api_key = "demo-secret-value";

    public void getUser(String username) {
        String query = "SELECT * FROM users WHERE name = '" + username + "'";
        System.out.println(query);
    }

    public void display(String input) {
        element.innerHTML = input;
    }

    public boolean login(String password) {
        return password.equals("admin123");
    }
}
''',
        "expected": {
            "Hardcoded Secret",
            "SQL Injection",
            "Debug Statement",
            "Cross-Site Scripting (XSS)",
            "Insecure Authentication",
        },
    },
    {
        "name": "Clean Python sample",
        "language": "Python",
        "filename": "sample_clean.py",
        "code": '''def calculate_total(price, quantity):
    if price < 0 or quantity < 0:
        raise ValueError("Values must be non-negative")
    return price * quantity
''',
        "expected": set(),
    },
]


def run_evaluation() -> dict:
    orchestrator = CodeReviewOrchestrator()
    results = []
    for sample in SAMPLES:
        findings = orchestrator.analyze(sample["code"], sample["language"])
        actual = {item.get("type") for item in findings}
        missing = sorted(sample["expected"] - actual)
        unexpected = sorted(actual - sample["expected"])
        remediation_complete = all(
            item.get("corrected_code")
            and item.get("fix_recommendation")
            and item.get("explanation")
            for item in findings
        )
        summary = orchestrator.generate_pr_summary(findings, sample["language"])
        summary_consistent = (
            summary.get("total_findings") == len(findings)
            and sum(summary.get("severity_breakdown", {}).values()) == len(findings)
        )
        results.append({
            "sample": sample["name"],
            "language": sample["language"],
            "expected_findings": sorted(sample["expected"]),
            "actual_findings": sorted(actual),
            "total_findings": len(findings),
            "missing_findings": missing,
            "unexpected_findings": unexpected,
            "remediation_complete": remediation_complete,
            "summary_consistent": summary_consistent,
            "passed": not missing and not unexpected and remediation_complete and summary_consistent,
            "findings": findings,
            "pr_summary": summary,
        })

    payload = {
        "generated_at": datetime.now().astimezone().isoformat(timespec="seconds"),
        "test_count": len(results),
        "passed": sum(1 for item in results if item["passed"]),
        "failed": sum(1 for item in results if not item["passed"]),
        "results": results,
    }
    RESULTS_PATH.write_text(json.dumps(payload, indent=2), encoding="utf-8")

    lines = [
        "# Milestone 4 — Sample Evaluation",
        "",
        f"Evaluation date: {payload['generated_at']}",
        "",
        "| Sample | Expected findings | Actual findings | Remediation | PR summary | Result |",
        "|---|---:|---:|---|---|---|",
    ]
    for item in results:
        lines.append(
            f"| {item['sample']} | {len(item['expected_findings'])} | "
            f"{item['total_findings']} | "
            f"{'Pass' if item['remediation_complete'] else 'Fail'} | "
            f"{'Pass' if item['summary_consistent'] else 'Fail'} | "
            f"{'Pass' if item['passed'] else 'Fail'} |"
        )
    lines += [
        "",
        f"**Result: {payload['passed']} of {payload['test_count']} samples passed.**",
        "",
        "## Findings by sample",
        "",
    ]
    for item in results:
        lines.append(f"### {item['sample']}")
        if item["actual_findings"]:
            for finding in item["findings"]:
                lines.append(
                    f"- {finding.get('type')} — {finding.get('severity')} "
                    f"(line {finding.get('line', 'not supplied')})"
                )
        else:
            lines.append("- No findings returned.")
        if item["missing_findings"]:
            lines.append(f"- Missing expected detections: {', '.join(item['missing_findings'])}")
        if item["unexpected_findings"]:
            lines.append(f"- Additional detections: {', '.join(item['unexpected_findings'])}")
        lines.append("")
    lines += [
        "## Interpretation",
        "",
        "These are controlled demonstration samples, not a representative benchmark. "
        "A pass means the configured rules returned the expected categories for these "
        "specific examples and the remediation/summary structures were populated. "
        "It does not establish general detection accuracy or prove that unflagged code is secure.",
        "",
        "Java validation remains structural rather than compiler-based. The detectors "
        "are pattern-based and may miss issues that require control-flow, data-flow, "
        "framework, or runtime analysis.",
        "",
    ]
    MARKDOWN_PATH.write_text("\n".join(lines), encoding="utf-8")
    print(f"Sample evaluation: {payload['passed']}/{payload['test_count']} passed")
    print(f"Detailed results: {RESULTS_PATH}")
    print(f"Evaluation report: {MARKDOWN_PATH}")
    return payload


if __name__ == "__main__":
    result = run_evaluation()
    raise SystemExit(0 if result["failed"] == 0 else 1)
