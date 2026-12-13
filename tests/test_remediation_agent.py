
from agents.remediation_agent import RemediationAgent

agent = RemediationAgent()

sample_code = '''
username = input("Username: ")
query = "SELECT * FROM users WHERE name = '" + username + "'"
'''

findings = [
    {
        "type": "SQL Injection",
        "severity": "HIGH",
        "line": 3,
        "message": "SQL query uses string concatenation.",
        "recommendation": "Use parameterized queries."
    },
    {
        "type": "Hardcoded Secret",
        "severity": "HIGH",
        "line": 2,
        "message": "A sensitive credential appears hardcoded."
    },
    {
        "type": "Debug Statement",
        "severity": "LOW",
        "line": 4,
        "message": "Print statement found."
    }
]

results = agent.remediate(
    sample_code,
    findings,
    language="Java"
)

for result in results:
    print("\nIssue:", result["type"])
    print("Severity:", result["severity"])
    print("Suggested Fix:", result["fix_recommendation"])
    print("Corrected Code:\n", result["corrected_code"])
    print("Explanation:", result["explanation"])
