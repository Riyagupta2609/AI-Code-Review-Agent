
from agents.security_agent import SecurityVulnerabilityAgent


agent = SecurityVulnerabilityAgent()


def run_test(test_name, code, expected_finding):
    findings = agent.analyze(code)

    detected = any(
        finding["type"] == expected_finding
        for finding in findings
    )

    print("\nTest:", test_name)
    print("Expected:", expected_finding)
    print("Detected:", detected)

    for finding in findings:
        print(finding)

    return detected


# Test 1: SQL Injection
sql_code = '''
def get_user(name):
    query = "SELECT * FROM users WHERE name = '" + name + "'"
    return query
'''

# Test 2: XSS
xss_code = '''
def display(user_input):
    html = "<h1>" + user_input + "</h1>"
    return html
'''

# Test 3: Hardcoded Secret
secret_code = '''
api_key = "my_secret_api_key_123"
'''

# Test 4: Insecure Authentication
auth_code = '''
def login(password):
    if password == "admin123":
        return True
'''

# Test 5: CSRF
csrf_code = '''
@app.route("/transfer", methods=["POST"])
def transfer_money():
    return "Transfer successful"
'''

# Test 6: Broken Access Control
access_code = '''
def delete_user(user_id):
    return "User deleted"
'''


results = []

results.append(run_test(
    "SQL Injection", sql_code, "SQL Injection"
))

results.append(run_test(
    "XSS", xss_code, "Cross-Site Scripting (XSS)"
))

results.append(run_test(
    "Hardcoded Secret", secret_code, "Hardcoded Secret"
))

results.append(run_test(
    "Insecure Authentication", auth_code, "Insecure Authentication"
))

results.append(run_test(
    "CSRF", csrf_code, "Cross-Site Request Forgery (CSRF)"
))

results.append(run_test(
    "Broken Access Control", access_code, "Broken Access Control"
))

print("\n========== FINAL TEST SUMMARY ==========")
print("Passed:", results.count(True))
print("Failed:", results.count(False))
