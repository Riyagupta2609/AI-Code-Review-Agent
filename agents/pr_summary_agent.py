
class PRSummaryAgent:

    def generate_summary(self, findings, language="Python"):

        total = len(findings)

        high = sum(1 for f in findings if f.get("severity") == "HIGH")
        medium = sum(1 for f in findings if f.get("severity") == "MEDIUM")
        low = sum(1 for f in findings if f.get("severity") == "LOW")

        if total == 0:
            overview = (
                f"No code quality or security issues were detected "
                f"in the submitted {language} code."
            )
        else:
            overview = (
                f"The {language} code review identified {total} findings, "
                f"including {high} HIGH, {medium} MEDIUM, "
                f"and {low} LOW severity issues."
            )

        # Sort findings by severity
        priority = {
            "HIGH": 1,
            "MEDIUM": 2,
            "LOW": 3
        }

        sorted_findings = sorted(
            findings,
            key=lambda f: priority.get(f.get("severity", "LOW"), 4)
        )

        fix_list = []

        for finding in sorted_findings:

            fix_list.append({
                "type": finding.get("type"),
                "severity": finding.get("severity"),
                "line": finding.get("line"),
                "issue": finding.get("message"),
                "recommended_fix": finding.get("fix_recommendation"),
                "corrected_code": finding.get("corrected_code")
            })

        if high > 0:
            conclusion = (
                "Critical security or quality issues require attention "
                "before the code is considered ready for approval."
            )
        elif medium > 0:
            conclusion = (
                "Some improvements are recommended before approval."
            )
        elif low > 0:
            conclusion = (
                "Only low-severity issues were identified. "
                "Consider addressing them to improve code quality."
            )
        else:
            conclusion = (
                "No findings were reported. The submitted code passed "
                "the current analysis rules."
            )

        return {
            "language": language,
            "executive_overview": overview,
            "severity_breakdown": {
                "HIGH": high,
                "MEDIUM": medium,
                "LOW": low
            },
            "total_findings": total,
            "prioritized_fix_list": fix_list,
            "conclusion": conclusion
        }
