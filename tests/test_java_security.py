
from agents.java_security_agent import JavaSecurityAgent

agent = JavaSecurityAgent()

java_code = """
class UserService {

    String password = "admin123";

    public void getUser(String name) {
        String query = "SELECT * FROM users WHERE name = '" + name + "'";
        System.out.println(query);
    }

    public void display(String input) {
        element.innerHTML = input;
    }

    public boolean login(String password) {
        return password.equals("admin123");
    }
}
"""

findings = agent.analyze(java_code)

for finding in findings:
    print(finding)

print("\nTotal Java findings:", len(findings))
