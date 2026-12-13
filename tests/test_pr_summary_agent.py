
from agents.pr_summary_agent import PRSummaryAgent

agent = PRSummaryAgent()

findings = [
    {
        "type": "Debug Statement",
        "severity": "LOW",
        "line": 4,
        "message": "Print statement found.",
        "fix_recommendation": "Use proper logging.",
        "corrected_code": "logging.info('Application started')"
    },
    {
        "type": "SQL Injection",
        "severity": "HIGH",
        "line": 5,
        "message": "SQL query uses string concatenation.",
        "fix_recommendation": "Use parameterized queries.",
        "corrected_code": "cursor.execute(query, (username,))"
    }
]

report = agent.generate_summary(findings, "Python")

print("\n========== PR REVIEW SUMMARY ==========")
print(report["executive_overview"])
print("\nSeverity Breakdown:")
print(report["severity_breakdown"])
print("\nTotal Findings:", report["total_findings"])

print("\nPrioritized Fix List:")

for item in report["prioritized_fix_list"]:
    print(item)

print("\nConclusion:")
print(report["conclusion"])
