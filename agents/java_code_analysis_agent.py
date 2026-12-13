
class JavaCodeAnalysisAgent:

    def analyze(self, code):
        findings = []
        lines = code.splitlines()

        for line_number, line in enumerate(lines, start=1):
            clean_line = line.strip()

            # Debug Statement
            if "System.out.println" in clean_line:
                findings.append({
                    "type": "Debug Statement",
                    "severity": "LOW",
                    "line": line_number,
                    "message": "Debug print statement found in Java code.",
                    "recommendation": "Use a proper logging framework."
                })

            # Empty Catch Block (same-line pattern)
            if "catch" in clean_line and "{}" in clean_line:
                findings.append({
                    "type": "Empty Catch Block",
                    "severity": "MEDIUM",
                    "line": line_number,
                    "message": "An empty catch block silently ignores exceptions.",
                    "recommendation": "Handle or log the exception appropriately."
                })

        return findings

