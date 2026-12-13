
class RemediationAgent:

    def remediate(self, code, findings, language="Python"):
        """
        Generates remediation suggestions and corrected code examples
        for detected findings.
        """

        results = []

        for finding in findings:

            issue_type = finding.get("type", "")
            severity = finding.get("severity", "LOW")
            line = finding.get("line", 0)
            message = finding.get("message", "")
            recommendation = finding.get("recommendation", "")

            fix = self.get_fix(issue_type, language)

            results.append({
                "type": issue_type,
                "severity": severity,
                "line": line,
                "message": message,
                "recommendation": recommendation,
                "fix_recommendation": fix["recommendation"],
                "corrected_code": fix["corrected_code"],
                "explanation": fix["explanation"],
                "best_practice": fix["best_practice"]
            })

        return results

    def get_fix(self, issue_type, language):

        language = language.lower()

        fixes = {

            "SQL Injection": {
                "recommendation":
                    "Use parameterized queries instead of string concatenation.",

                "python": {
                    "corrected_code": '''
cursor.execute(
    "SELECT * FROM users WHERE username = ?",
    (username,)
)
''',
                    "explanation":
                        "Parameterized queries keep user input separate from SQL commands.",

                    "best_practice":
                        "Always use parameterized queries when handling database input."
                },

                "java": {
                    "corrected_code": '''
String query = "SELECT * FROM users WHERE username = ?";
PreparedStatement stmt = connection.prepareStatement(query);
stmt.setString(1, username);
ResultSet result = stmt.executeQuery();
''',
                    "explanation":
                        "PreparedStatement safely binds user input as query parameters.",

                    "best_practice":
                        "Use PreparedStatement instead of building SQL queries through concatenation."
                }
            },

            "Hardcoded Secret": {
                "recommendation":
                    "Store credentials in environment variables or a secure secret manager.",

                "python": {
                    "corrected_code": '''
import os

API_KEY = os.getenv("API_KEY")
''',
                    "explanation":
                        "The application reads the secret from its environment instead of exposing it in source code.",

                    "best_practice":
                        "Never commit passwords, API keys or tokens to source control."
                },

                "java": {
                    "corrected_code": '''
String apiKey = System.getenv("API_KEY");
''',
                    "explanation":
                        "The application retrieves the secret from an environment variable.",

                    "best_practice":
                        "Keep credentials outside source code and protect the environment where they are stored."
                }
            },

            "Cross-Site Scripting (XSS)": {
                "recommendation":
                    "Escape untrusted input or use safe output methods.",

                "python": {
                    "corrected_code": '''
from html import escape

safe_input = escape(user_input)
''',
                    "explanation":
                        "HTML escaping prevents untrusted characters from being interpreted as executable markup.",

                    "best_practice":
                        "Encode untrusted data according to its output context."
                },

                "java": {
                    "corrected_code": '''
element.textContent = userInput;
''',
                    "explanation":
                        "textContent treats the input as text rather than interpreting it as HTML.",

                    "best_practice":
                        "Avoid inserting untrusted input through innerHTML."
                }
            },

            "Insecure Authentication": {
                "recommendation":
                    "Use secure password hashing and verification instead of plaintext comparisons.",

                "python": {
                    "corrected_code": '''
from werkzeug.security import check_password_hash

if check_password_hash(stored_password_hash, password):
    print("Login successful")
''',
                    "explanation":
                        "Password verification uses a stored password hash instead of comparing plaintext passwords.",

                    "best_practice":
                        "Store passwords using a suitable password hashing algorithm such as Argon2 or bcrypt."
                },

                "java": {
                    "corrected_code": '''
// Example using a BCrypt password encoder
if (passwordEncoder.matches(password, storedPasswordHash)) {
    // Login successful
}
''',
                    "explanation":
                        "The supplied password is checked against a securely stored password hash.",

                    "best_practice":
                        "Use a trusted password hashing library rather than storing or comparing plaintext passwords."
                }
            },

            "Cross-Site Request Forgery (CSRF)": {
                "recommendation":
                    "Enable CSRF protection for state-changing requests.",

                "python": {
                    "corrected_code": '''
from flask_wtf.csrf import CSRFProtect

csrf = CSRFProtect(app)
''',
                    "explanation":
                        "CSRF protection validates requests using anti-CSRF tokens.",

                    "best_practice":
                        "Protect state-changing web requests with CSRF tokens and secure cookie settings."
                },

                "java": {
                    "corrected_code": '''
// Enable CSRF protection in Spring Security
http.csrf(csrf -> csrf.enable());
''',
                    "explanation":
                        "Spring Security can validate CSRF tokens for state-changing requests.",

                    "best_practice":
                        "Keep framework CSRF protection enabled where browser-based authentication is used."
                }
            },

            "Broken Access Control": {
                "recommendation":
                    "Verify user permissions on the server before performing sensitive operations.",

                "python": {
                    "corrected_code": '''
def delete_user(current_user, target_user):
    if not current_user.is_admin:
        raise PermissionError("Access denied")

    # Perform deletion only after authorization
''',
                    "explanation":
                        "The operation checks the user's authorization before allowing a sensitive action.",

                    "best_practice":
                        "Apply server-side authorization checks to every sensitive operation."
                },

                "java": {
                    "corrected_code": '''
if (!currentUser.hasRole("ADMIN")) {
    throw new AccessDeniedException("Access denied");
}

// Perform the sensitive operation
''',
                    "explanation":
                        "The operation verifies the user's role before proceeding.",

                    "best_practice":
                        "Enforce authorization on the server, not just in the user interface."
                }
            },

            "Debug Statement": {
                "recommendation":
                    "Remove debugging output or replace it with proper logging.",

                "python": {
                    "corrected_code": '''
import logging

logging.basicConfig(level=logging.INFO)
logging.info("Application started")
''',
                    "explanation":
                        "A logging framework provides controlled and configurable application logs.",

                    "best_practice":
                        "Avoid exposing sensitive information through debug output."
                },

                "java": {
                    "corrected_code": '''
private static final Logger logger =
    LoggerFactory.getLogger(MyClass.class);

logger.info("Application started");
''',
                    "explanation":
                        "A logging framework provides configurable logging levels.",

                    "best_practice":
                        "Use a logging framework such as SLF4J instead of System.out.println."
                }
            },

            "Broad Exception Handling": {
                "recommendation":
                    "Catch specific exception types and handle them appropriately.",

                "python": {
                    "corrected_code": '''
try:
    result = perform_operation()
except ValueError as error:
    logging.error("Invalid value: %s", error)
''',
                    "explanation":
                        "Specific exception handling avoids hiding unrelated errors.",

                    "best_practice":
                        "Catch only the exceptions that the application can handle."
                }
            },

            "Empty Catch Block": {
                "recommendation":
                    "Handle or log the exception instead of silently ignoring it.",

                "java": {
                    "corrected_code": '''
try {
    performOperation();
} catch (IOException error) {
    logger.error("Operation failed", error);
}
''',
                    "explanation":
                        "Logging the exception makes failures visible and easier to debug.",

                    "best_practice":
                        "Never silently swallow exceptions."
                }
            },

            "Long Function": {
                "recommendation":
                    "Split the function into smaller functions with focused responsibilities.",

                "python": {
                    "corrected_code": '''
def validate_user(user):
    # Validation logic
    pass

def save_user(user):
    # Database logic
    pass

def process_user(user):
    validate_user(user)
    save_user(user)
''',
                    "explanation":
                        "Smaller functions make code easier to understand, test and maintain.",

                    "best_practice":
                        "Follow the single responsibility principle."
                }
            },

            "Deep Nesting": {
                "recommendation":
                    "Reduce nested conditions using early returns or separate functions.",

                "python": {
                    "corrected_code": '''
def process_user(user):
    if not user:
        return

    if not user.is_active:
        return

    perform_operation(user)
''',
                    "explanation":
                        "Early returns reduce unnecessary nesting and improve readability.",

                    "best_practice":
                        "Keep control flow simple and avoid deeply nested conditions."
                }
            },

            "Syntax Error": {
                "recommendation":
                    "Correct the reported syntax error before analyzing or running the code.",

                "python": {
                    "corrected_code": "# Review the reported line and correct its syntax.",
                    "explanation":
                        "The code must be syntactically valid before further analysis.",

                    "best_practice":
                        "Validate code syntax after making changes."
                },

                "java": {
                    "corrected_code": "// Review the reported line and correct its syntax.",
                    "explanation":
                        "The code must follow Java syntax rules before compilation.",

                    "best_practice":
                        "Compile and validate Java code after making changes."
                }
            }
        }

        default = {
            "recommendation": "Review the reported issue and apply the recommended correction.",
            "corrected_code": "// Review and correct this issue manually.",
            "explanation": "This finding does not yet have a dedicated automatic fix template.",
            "best_practice": "Follow secure coding and maintainability guidelines."
        }

        fix = fixes.get(issue_type)

        if not fix:
            return default

        language_fix = fix.get(language)

        if not language_fix:
            return default

        return {
            "recommendation": fix["recommendation"],
            "corrected_code": language_fix["corrected_code"].strip(),
            "explanation": language_fix["explanation"],
            "best_practice": language_fix["best_practice"]
        }
