
from agents.orchestrator import CodeReviewOrchestrator

orchestrator = CodeReviewOrchestrator()

# Python test
python_code = """
def login(password):
    secret = "admin123"
    print(secret)
    query = "SELECT * FROM users WHERE name = '" + password
"""

# Java test
java_code = """
class UserService {
    String password = "admin123";

    public void getUser(String name) {
        String query = "SELECT * FROM users WHERE name = '" + name + "'";
        System.out.println(query);
    }
}
"""

print("========== PYTHON ANALYSIS ==========")
python_findings = orchestrator.analyze(python_code, "Python")

for finding in python_findings:
    print(finding)

print("\nTotal Python findings:", len(python_findings))


print("\n========== JAVA ANALYSIS ==========")
java_findings = orchestrator.analyze(java_code, "Java")

for finding in java_findings:
    print(finding)

print("\nTotal Java findings:", len(java_findings))

summary = orchestrator.generate_pr_summary(
    python_findings, "Python"
)

print("\n========== PYTHON PR SUMMARY ==========")
print(summary)

java_summary = orchestrator.generate_pr_summary(
    java_findings, "Java"
)

print("\n========== JAVA PR SUMMARY ==========")
print(java_summary)