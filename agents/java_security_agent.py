
import re


class JavaSecurityAgent:

    def analyze(self, code):

        findings = []
        lines = code.splitlines()

        for line_number, line in enumerate(lines, start=1):

            clean_line = line.strip()

            # 1. Hardcoded Secret
            if re.search(
                r'(password|api_key|secret|token)\s*=\s*"[^"]+"',
                clean_line,
                re.IGNORECASE
            ):
                findings.append({
                    "type": "Hardcoded Secret",
                    "severity": "HIGH",
                    "line": line_number,
                    "message": "A sensitive credential appears to be hardcoded.",
                    "recommendation": "Use environment variables or a secure secret manager."
                })

            # 2. SQL Injection
            if (
                re.search(r'(SELECT|INSERT|UPDATE|DELETE)', clean_line, re.IGNORECASE)
                and "+" in clean_line
            ):
                findings.append({
                    "type": "SQL Injection",
                    "severity": "HIGH",
                    "line": line_number,
                    "message": "SQL query may be constructed using string concatenation.",
                    "recommendation": "Use PreparedStatement with parameterized queries."
                })

            # 3. XSS
            if (
                "innerHTML" in clean_line
                and "=" in clean_line
            ):
                findings.append({
                    "type": "Cross-Site Scripting (XSS)",
                    "severity": "HIGH",
                    "line": line_number,
                    "message": "HTML content may contain untrusted user input.",
                    "recommendation": "Escape untrusted input or use safe DOM APIs."
                })

            # 4. Insecure Authentication
            if re.search(
                r'password\s*\.equals\s*\(\s*"[^"]+"',
                clean_line,
                re.IGNORECASE
            ):
                findings.append({
                    "type": "Insecure Authentication",
                    "severity": "HIGH",
                    "line": line_number,
                    "message": "Password appears to be compared with a plaintext value.",
                    "recommendation": "Use secure password hashing and verification."
                })


            # 6. Empty Catch Block
            if re.search(r'catch\s*\([^)]*\)\s*\{\s*\}', clean_line):
                findings.append({
                    "type": "Empty Catch Block",
                    "severity": "MEDIUM",
                    "line": line_number,
                    "message": "An empty catch block silently ignores exceptions.",
                    "recommendation": "Handle or log the exception appropriately."
                })

        return findings
