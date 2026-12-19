
from concurrent.futures import ThreadPoolExecutor

from agents.code_analysis_agent import CodeAnalysisAgent
from agents.security_agent import SecurityVulnerabilityAgent
from agents.java_code_analysis_agent import JavaCodeAnalysisAgent
from agents.java_security_agent import JavaSecurityAgent
from agents.remediation_agent import RemediationAgent
from agents.pr_summary_agent import PRSummaryAgent

class CodeReviewOrchestrator:

    def __init__(self):
        self.code_agent = CodeAnalysisAgent()
        self.security_agent = SecurityVulnerabilityAgent()

        self.java_code_agent = JavaCodeAnalysisAgent()
        self.java_security_agent = JavaSecurityAgent()
        self.remediation_agent = RemediationAgent()
        self.summary_agent = PRSummaryAgent()

    def analyze(self, code, language="Python"):

        if language.lower() == "java":
            code_agent = self.java_code_agent
            security_agent = self.java_security_agent
        else:
            code_agent = self.code_agent
            security_agent = self.security_agent

        # Run both agents in parallel
        with ThreadPoolExecutor(max_workers=2) as executor:

            code_future = executor.submit(
                code_agent.analyze,
                code
            )

            security_future = executor.submit(
                security_agent.analyze,
                code
            )

            code_findings = code_future.result()
            security_findings = security_future.result()

        # Merge results and remove duplicate reports produced by overlapping
        # rules in the two agents (for example, an empty Java catch block).
        merged_findings = code_findings + security_findings
        all_findings = []
        seen_findings = set()

        for finding in merged_findings:
            key = (
                str(finding.get("type", "")).strip().lower(),
                str(finding.get("severity", "LOW")).strip().upper(),
                finding.get("line")
            )
            if key in seen_findings:
                continue
            seen_findings.add(key)
            all_findings.append(finding)

        all_findings.sort(
            key=lambda finding: finding.get("line", 0) or 0
        )

        # Generate remediation for all detected findings
        remediated_findings = self.remediation_agent.remediate(
            code,
            all_findings,
            language
        )

        return remediated_findings

    def generate_pr_summary(self, findings, language="Python"):
        return self.summary_agent.generate_summary(findings, language)
