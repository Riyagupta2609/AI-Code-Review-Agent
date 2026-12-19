from __future__ import annotations

from datetime import datetime
from html import escape
import ast
from io import BytesIO
import re
from typing import Any

from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (
    HRFlowable, KeepTogether, PageBreak, Paragraph, Preformatted,
    SimpleDocTemplate, Spacer, Table, TableStyle,
)

NAVY = colors.HexColor("#24364B")
INK = colors.HexColor("#273444")
MUTED = colors.HexColor("#64748B")
PALE = colors.HexColor("#F3F6F9")
RULE = colors.HexColor("#D9E0E7")
HIGH = colors.HexColor("#A33A3A")
MEDIUM = colors.HexColor("#9A6818")
LOW = colors.HexColor("#526B83")


def _plain(value: Any, fallback: str = "Not provided") -> str:
    if value is None:
        return fallback
    text = str(value).strip()
    return text if text else fallback


def _p(value: Any, style) -> Paragraph:
    return Paragraph(escape(_plain(value)).replace("\n", "<br/>"), style)


def _severity(value: Any) -> str:
    value = _plain(value, "LOW").upper()
    return value if value in {"HIGH", "MEDIUM", "LOW"} else "LOW"


def _counts(findings: list[dict]) -> dict[str, int]:
    result = {"HIGH": 0, "MEDIUM": 0, "LOW": 0}
    for finding in findings:
        result[_severity(finding.get("severity"))] += 1
    return result


def _source_metrics(source: str, language: str) -> dict[str, int]:
    lines = source.splitlines()
    if language.lower() == "java":
        patterns = {
            "functions / methods": r"\b\w+\s+\w+\s*\([^;]*\)\s*\{",
            "classes": r"\bclass\s+\w+",
            "loops": r"\b(for|while|do)\b",
            "conditionals": r"\b(if|else|switch|case)\b",
            "exception handlers": r"\b(try|catch|finally|throw)\b",
            "imports": r"^\s*import\s+",
            "database-related calls": r"(Statement|PreparedStatement|executeQuery|executeUpdate)",
            "output statements": r"System\.out\.(print|println)",
        }
    else:
        patterns = {
            "functions": r"^\s*def\s+\w+\s*\(",
            "classes": r"^\s*class\s+\w+",
            "loops": r"\b(for|while)\b",
            "conditionals": r"\b(if|elif|else)\b",
            "exception handlers": r"\b(try|except|finally|raise)\b",
            "imports": r"^\s*(import|from)\s+",
            "database-related calls": r"(execute|executemany|cursor\s*\()",
        }
    return {
        "total lines": len(lines),
        "non-empty lines": sum(bool(line.strip()) for line in lines),
        **{label: sum(bool(re.search(pattern, line)) for line in lines) for label, pattern in patterns.items()},
    }


def _context(source: str, line: Any, radius: int = 3) -> str | None:
    if not source or line is None:
        return None
    try:
        target = int(line)
    except (TypeError, ValueError):
        return None
    lines = source.splitlines()
    if target < 1 or target > len(lines):
        return None
    start, end = max(1, target - radius), min(len(lines), target + radius)
    width = len(str(end))
    return "\n".join(f"{i:>{width}} {'>' if i == target else ' '} {lines[i - 1]}" for i in range(start, end + 1))



def _source_walkthrough(source: str, language: str) -> list[tuple[int, str]]:
    """Return cautious, syntax-based explanations for recognizable statements."""
    results: list[tuple[int, str]] = []
    if not source.strip():
        return results
    if language.lower() == "python":
        try:
            tree = ast.parse(source)
        except SyntaxError:
            return [(i, "This line could not be structurally interpreted because the submitted Python source did not parse successfully.")
                    for i, line in enumerate(source.splitlines(), 1) if line.strip()][:80]

        def call_name(node):
            if isinstance(node, ast.Name):
                return node.id
            if isinstance(node, ast.Attribute):
                prefix = call_name(node.value)
                return f"{prefix}.{node.attr}" if prefix else node.attr
            return "the called operation"

        def visit(node, depth=0):
            if not isinstance(node, ast.stmt):
                return
            line = getattr(node, "lineno", 1)
            indent = "  " * min(depth, 4)
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                args = [a.arg for a in node.args.args]
                detail = f"Defines function '{node.name}' with parameters ({', '.join(args)}). Its body runs when the function is called."
                doc = ast.get_docstring(node)
                if doc:
                    detail += f" Docstring: {doc[:220]}"
            elif isinstance(node, ast.ClassDef):
                detail = f"Defines class '{node.name}', which groups related attributes and methods."
            elif isinstance(node, (ast.Import, ast.ImportFrom)):
                detail = "Imports external or project modules so their names can be used in this file."
            elif isinstance(node, ast.Assign):
                targets = ", ".join(ast.unparse(t) for t in node.targets)
                detail = f"Assigns the result of an expression to {targets}."
            elif isinstance(node, ast.AnnAssign):
                detail = f"Declares or assigns '{ast.unparse(node.target)}' with a type annotation."
            elif isinstance(node, ast.If):
                detail = f"Evaluates the condition '{ast.unparse(node.test)}' and selects the matching branch."
            elif isinstance(node, (ast.For, ast.AsyncFor)):
                detail = f"Iterates over '{ast.unparse(node.iter)}', assigning each item to '{ast.unparse(node.target)}'."
            elif isinstance(node, ast.While):
                detail = f"Repeats its body while '{ast.unparse(node.test)}' remains true."
            elif isinstance(node, ast.Try):
                detail = "Runs a protected block and routes raised exceptions to matching handlers."
            elif isinstance(node, ast.Return):
                detail = "Returns a value to the caller and ends the current function execution."
            elif isinstance(node, ast.Raise):
                detail = "Raises an exception, transferring control to an applicable exception handler."
            elif isinstance(node, (ast.With, ast.AsyncWith)):
                detail = "Enters a context-managed block and performs its exit/cleanup behaviour when the block ends."
            elif isinstance(node, ast.Expr) and isinstance(node.value, ast.Call):
                detail = f"Calls '{call_name(node.value.func)}' with the supplied arguments."
            elif isinstance(node, ast.Expr) and isinstance(node.value, ast.Constant) and isinstance(node.value.value, str):
                detail = "Provides a documentation string or standalone string expression."
            elif isinstance(node, ast.Expr):
                detail = "Evaluates an expression for its effect."
            elif isinstance(node, ast.Pass):
                detail = "Contains a placeholder statement; it performs no operation."
            elif isinstance(node, ast.Assert):
                detail = f"Checks the assertion '{ast.unparse(node.test)}' and raises an error if it is false."
            else:
                detail = f"Executes a {type(node).__name__} statement."
            results.append((line, indent + detail))
            for child in ast.iter_child_nodes(node):
                if isinstance(child, ast.stmt):
                    visit(child, depth + 1)

        for statement in tree.body:
            visit(statement)
        return results[:120]

    # Java fallback: explain recognizable declarations and control-flow statements.
    patterns = [
        (r"^\s*package\s+", "Declares the package namespace for this Java source file."),
        (r"^\s*import\s+", "Imports a Java class or package so its types can be referenced."),
        (r"\bclass\s+(\w+)", "Declares a class that groups fields, constructors and methods."),
        (r"\binterface\s+(\w+)", "Declares an interface describing methods that implementing classes must provide."),
        (r"\bif\s*\(", "Evaluates a condition and chooses whether the associated branch executes."),
        (r"\belse\b", "Defines the alternative branch used when the preceding condition is false."),
        (r"\b(for|while)\s*\(", "Defines a loop that repeats statements while its iteration condition permits."),
        (r"\btry\s*\{", "Begins a protected block whose exceptions may be handled by catch clauses."),
        (r"\bcatch\s*\(", "Handles an exception of the declared type if it is thrown in the associated try block."),
        (r"\bfinally\s*\{", "Defines cleanup statements that run after the try/catch sequence."),
        (r"\breturn\b", "Returns control (and optionally a value) to the caller."),
        (r"\bthrow\b", "Raises an exception and transfers control to an applicable handler."),
        (r"\bSystem\.out\.print", "Writes text or a value to standard output."),
        (r"\.execute(Query|Update)?\s*\(", "Invokes a database execution method; inspect how query values are supplied."),
    ]
    for number, line in enumerate(source.splitlines(), 1):
        stripped = line.strip()
        if not stripped or stripped.startswith(("//", "*", "/*")):
            continue
        for pattern, explanation in patterns:
            if re.search(pattern, stripped):
                results.append((number, explanation))
                break
    return results[:120]

def _why_it_matters(finding: dict) -> str:
    explicit = finding.get("explanation") or finding.get("best_practice")
    if explicit:
        return str(explicit)
    issue = _plain(finding.get("type"), "Code quality issue").lower()
    explanations = {
        "sql injection": "The query construction may allow input data to be interpreted as part of the SQL command. If untrusted input reaches the query without parameter binding, an attacker may alter the intended query logic.",
        "cross-site scripting": "The application may place data into a browser-rendered page without adequate output encoding or sanitization. A browser could interpret attacker-controlled content as markup or script.",
        "hardcoded secret": "A credential or token embedded in source code can be exposed through source control, shared archives, logs or deployed packages. Anyone obtaining the value may be able to use the associated service or account.",
        "insecure authentication": "The detected authentication pattern may not adequately protect credentials or verify identity. The exact risk depends on the surrounding authentication flow and deployment configuration.",
        "debug statement": "Debug output can expose internal values or implementation details and create noisy production logs. Remove it or replace it with controlled application logging.",
        "empty catch block": "An exception is caught but no handling or reporting is visible. The program may continue in an invalid state while the original failure is hidden, making faults difficult to diagnose.",
        "bare except": "A broad exception handler can catch errors the program did not intend to suppress. This may hide programming defects or interrupt expected error handling.",
    }
    for key, explanation in explanations.items():
        if key in issue:
            return explanation
    return "The finding identifies a pattern that the configured analysis rules consider risky or maintainability-related. Review the surrounding control flow and data sources to determine its effect in this application."


def _technical_explanation(finding: dict, language: str) -> str:
    """Explain the likely code-level failure mode without claiming runtime proof."""
    issue = _plain(finding.get("type"), "Code issue").lower()
    explanations = [
        ("sql", "The flagged code appears to construct or execute a database query. The error is mixing query instructions with values that may originate outside the program. If untrusted values are concatenated into SQL text, the database can interpret part of the value as SQL syntax rather than data. The exact exploitability depends on the input source, validation and database call path."),
        ("xss", "The flagged code appears to place a value into content rendered by a browser. The error is treating data as trusted markup or script. If the value can be influenced by a user and is inserted without context-appropriate encoding or sanitization, the browser may interpret it as executable content."),
        ("hardcoded", "The code contains a credential-like value directly in the source. The error is storing an operational secret in a file that may be committed, copied, logged or distributed. Move it to protected configuration and rotate any credential that may already have been exposed."),
        ("authentication", "The flagged authentication logic may use an unsafe credential-handling or identity-verification pattern. This can weaken password storage or identity checks. Confirm the full login and session flow; use a vetted password-hashing and verification mechanism and protect sessions."),
        ("empty catch", "The catch block receives an exception but contains no meaningful handling, logging or rethrow. The error is that a failure can be silently discarded. Later code may continue even though an operation did not complete, and the original cause becomes difficult to diagnose."),
        ("bare except", "The handler catches a broad set of exceptions rather than the specific failures expected at this point. This can hide unrelated programming errors. Catch expected exception types and either recover deliberately or propagate unexpected failures."),
        ("debug", "The statement writes diagnostic output directly to the console. This may expose internal values, create noisy production output or bypass application logging controls. Remove temporary output or replace it with structured logging, ensuring sensitive values are not logged."),
        ("long function", "The function exceeds the configured maintainability threshold. This is not automatically a runtime defect, but it can combine responsibilities, make branches harder to reason about and increase the risk that a change affects unrelated behaviour. Extract cohesive helper functions and add regression tests."),
        ("nesting", "The code has several nested control-flow levels. Deep nesting makes execution paths harder to follow and edge cases easier to overlook. Consider guard clauses, smaller functions or simpler branching while preserving the same conditions."),
    ]
    for key, explanation in explanations:
        if key in issue:
            return explanation
    return "The configured static-analysis rule matched a code pattern at this location. This is a potential defect or maintainability concern, not proof that a runtime failure has occurred. Review surrounding inputs, branches, data flow and caller behaviour to establish the exact impact before changing the code."


def _table(story, rows, widths, header=True):
    tbl = Table(rows, colWidths=widths, repeatRows=1 if header else 0, hAlign="LEFT")
    commands = [("GRID", (0, 0), (-1, -1), .4, RULE), ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("LEFTPADDING", (0, 0), (-1, -1), 7), ("RIGHTPADDING", (0, 0), (-1, -1), 7),
                ("TOPPADDING", (0, 0), (-1, -1), 6), ("BOTTOMPADDING", (0, 0), (-1, -1), 6)]
    if header:
        commands.append(("BACKGROUND", (0, 0), (-1, 0), NAVY))
    tbl.setStyle(TableStyle(commands))
    story.append(tbl)


def build_report_pdf(report_data: dict) -> bytes:
    """Format a completed review into a detailed report; does not execute or reanalyse source."""
    findings = report_data.get("findings") or []
    findings = [f for f in findings if isinstance(f, dict)] if isinstance(findings, list) else []
    findings.sort(key=lambda f: ({"HIGH": 0, "MEDIUM": 1, "LOW": 2}[_severity(f.get("severity"))], int(f.get("line") or 0)))
    language = _plain(report_data.get("language"), "Unspecified")
    filename = _plain(report_data.get("filename"), "Source file not specified")
    source = str(report_data.get("source_code") or "")
    summary = report_data.get("pr_summary") or {}
    if not isinstance(summary, dict):
        summary = {}
    counts = _counts(findings)
    health_score = report_data.get("health_score")
    health_status = _plain(report_data.get("health_status"), "Not assessed")
    overview = _plain(summary.get("executive_overview"), f"The review recorded {len(findings)} finding(s) in the submitted {language} source.")
    conclusion = _plain(summary.get("conclusion"), "Review the findings and validate all suggested changes before merging." if findings else "No findings were returned by the configured analysis rules.")
    metrics = _source_metrics(source, language) if source else {}

    buf = BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=A4, rightMargin=18*mm, leftMargin=18*mm, topMargin=19*mm, bottomMargin=18*mm,
                            title="Detailed Code Review Report", author="AI Code Review and Security Analysis Agent")
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(name="RTitle", parent=styles["Title"], fontName="Helvetica-Bold", fontSize=21, leading=26, textColor=NAVY, alignment=TA_LEFT, spaceAfter=5))
    styles.add(ParagraphStyle(name="SubX", parent=styles["Normal"], fontSize=9, leading=13, textColor=MUTED, spaceAfter=9))
    styles.add(ParagraphStyle(name="HeadX", parent=styles["Heading2"], fontName="Helvetica-Bold", fontSize=12, leading=15, textColor=NAVY, spaceBefore=9, spaceAfter=6, keepWithNext=True))
    styles.add(ParagraphStyle(name="SubHeadX", parent=styles["Heading3"], fontName="Helvetica-Bold", fontSize=9.5, leading=12, textColor=INK, spaceBefore=5, spaceAfter=3, keepWithNext=True))
    styles.add(ParagraphStyle(name="BodyX", parent=styles["BodyText"], fontSize=8.6, leading=12, textColor=INK, spaceAfter=5))
    styles.add(ParagraphStyle(name="SmallX", parent=styles["BodyText"], fontSize=7.4, leading=9.5, textColor=MUTED, spaceAfter=3))
    styles.add(ParagraphStyle(name="CellX", parent=styles["BodyText"], fontSize=7.7, leading=9.8, textColor=INK))
    styles.add(ParagraphStyle(name="HeaderCellX", parent=styles["BodyText"], fontName="Helvetica-Bold", fontSize=7.7, leading=9.5, textColor=colors.white))
    styles.add(ParagraphStyle(name="CodeX", fontName="Courier", fontSize=6.6, leading=8.2, textColor=INK, backColor=PALE, borderColor=RULE, borderWidth=.35, borderPadding=5, splitLongWords=1, spaceBefore=3, spaceAfter=5))

    P = lambda value, style="BodyX": Paragraph(escape(_plain(value)).replace("\n", "<br/>"), styles[style])
    H = lambda value: Paragraph(value, styles["HeadX"])
    SH = lambda value: Paragraph(value, styles["SubHeadX"])
    story = [Paragraph("Detailed Code Review Report", styles["RTitle"]),
             Paragraph("Technical findings, source context, security implications and remediation guidance", styles["SubX"]),
             HRFlowable(width="100%", thickness=1, color=NAVY, spaceAfter=9)]
    meta = [
        [P("Language", "CellX"), P(language, "CellX"), P("Source file", "CellX"), P(filename, "CellX")],
        [P("Generated", "CellX"), P(datetime.now().astimezone().strftime("%d %B %Y, %H:%M %Z"), "CellX"), P("Total findings", "CellX"), P(len(findings), "CellX")],
        [P("Code health", "CellX"), P(f"{health_score}/100" if health_score is not None else "Not calculated", "CellX"), P("Assessment", "CellX"), P(health_status, "CellX")],
    ]
    _table(story, meta, [25*mm, 56*mm, 28*mm, 59*mm], header=False)
    story += [H("1. Executive summary"), P(overview), P("This report combines the completed analysis output with source excerpts, technical explanations and a prioritized correction plan. It is intended to help a developer understand the flagged code and decide what to change. The report does not modify the submitted file.")]
    severity_rows = [[Paragraph("Severity", styles["HeaderCellX"]), Paragraph("Count", styles["HeaderCellX"]), Paragraph("Interpretation and response", styles["HeaderCellX"])]]
    priority_text = {"HIGH": "Address before release or merge; assess exposure and exploitability.", "MEDIUM": "Plan a correction; verify surrounding logic and add regression coverage.", "LOW": "Improve maintainability or remove avoidable operational noise."}
    for level in ("HIGH", "MEDIUM", "LOW"):
        severity_rows.append([P(level, "CellX"), P(counts[level], "CellX"), P(priority_text[level], "CellX")])
    story.append(SH("Finding distribution"))
    _table(story, severity_rows, [28*mm, 20*mm, 120*mm])
    story.append(SH("Dashboard overview"))
    dashboard_rows = [[Paragraph("Dashboard metric", styles["HeaderCellX"]), Paragraph("Displayed result", styles["HeaderCellX"]), Paragraph("Meaning", styles["HeaderCellX"])]]
    dashboard_rows.extend([
        [P("Total findings", "CellX"), P(len(findings), "CellX"), P("Number of findings returned by the configured analysis agents.", "CellX")],
        [P("HIGH severity", "CellX"), P(counts["HIGH"], "CellX"), P("Highest-priority issues for security or correctness review.", "CellX")],
        [P("MEDIUM severity", "CellX"), P(counts["MEDIUM"], "CellX"), P("Issues requiring planned correction and focused tests.", "CellX")],
        [P("LOW severity", "CellX"), P(counts["LOW"], "CellX"), P("Lower-impact quality or diagnostic improvements.", "CellX")],
        [P("Code health score", "CellX"), P(f"{health_score}/100" if health_score is not None else "Not calculated", "CellX"), P("Project-specific heuristic, not a formal security rating.", "CellX")],
        [P("Code health status", "CellX"), P(health_status, "CellX"), P("Label derived from the project's score thresholds.", "CellX")],
    ])
    _table(story, dashboard_rows, [37*mm, 30*mm, 101*mm])
    story.append(SH("Dashboard findings table"))
    finding_rows = [[Paragraph("#", styles["HeaderCellX"]), Paragraph("Finding", styles["HeaderCellX"]), Paragraph("Severity", styles["HeaderCellX"]), Paragraph("Line", styles["HeaderCellX"]), Paragraph("Reported issue", styles["HeaderCellX"])]]
    for idx, item in enumerate(findings, 1):
        finding_rows.append([P(idx, "CellX"), P(item.get("type", "Code finding"), "CellX"), P(_severity(item.get("severity")), "CellX"), P(item.get("line", "—"), "CellX"), P(item.get("message", "No message supplied"), "CellX")])
    if len(finding_rows) == 1:
        finding_rows.append([P("—", "CellX"), P("No findings", "CellX"), P("—", "CellX"), P("—", "CellX"), P("No configured rule matched the submitted code in this run.", "CellX")])
    _table(story, finding_rows, [9*mm, 39*mm, 20*mm, 15*mm, 85*mm])

    story += [H("2. Understanding the submitted source"), P("This section describes the file structurally using recognizable language constructs. These are pattern counts, not a full syntax-tree analysis or proof of runtime behaviour.")]
    if source:
        metric_rows = [[Paragraph("Source characteristic", styles["HeaderCellX"]), Paragraph("Observed count", styles["HeaderCellX"])]]
        metric_rows.extend([[P(label, "CellX"), P(value, "CellX")] for label, value in metrics.items()])
        _table(story, metric_rows, [105*mm, 63*mm])
        story += [SH("How to interpret the structure"), P(f"The file contains {metrics['total lines']} lines, including {metrics['non-empty lines']} non-empty lines. Function or method definitions identify reusable operations; classes group related state and behaviour; loops repeat operations; conditional statements select execution paths; and exception handlers define how failures are intercepted. Imports indicate external modules, while database-related patterns point to areas where query construction and data handling deserve attention."), P("These counts do not establish the business purpose of every function. The source listing in Appendix A allows a reviewer to trace the findings to the exact submitted text.")]
        walkthrough = _source_walkthrough(source, language)
        story.append(SH("Source walkthrough: what the statements do"))
        story.append(P("The following notes are generated from recognizable syntax. They describe the role of each statement type and named operation; they should be read with the source and are not a claim about unobserved runtime data or business requirements.", "SmallX"))
        for line_no, explanation in walkthrough:
            story.append(P(f"Line {line_no}: {explanation}", "SmallX"))
    else:
        story.append(P("The original source was not attached to the report request. Include the validated source text in the frontend report payload to enable code excerpts, structural counts and a meaningful source walkthrough."))
    story += [SH("How the review pipeline processes this file"), P("The application first validates the submitted code. It then selects the Python or Java analysis agents, runs code-quality and security checks, combines and deduplicates overlapping findings, and enriches findings with remediation guidance and a pull-request summary. The PDF endpoint receives this completed result and formats it; it does not execute the submitted program or rerun the analysis agents."),
              P("Important interpretation: the report explains the detected patterns and the nearby source lines. It does not claim to understand every business rule or every possible runtime path in the application.", "SmallX")]
    story.append(H("3. Detailed finding analysis"))
    if not findings:
        story.append(P("No findings were returned by the configured checks. This means no issue matched the currently implemented rules in this run; it is not proof that the program is defect-free or secure."))
    for index, finding in enumerate(findings, 1):
        issue = _plain(finding.get("type"), "Code finding")
        level = _severity(finding.get("severity"))
        line = finding.get("line")
        severity_color = {"HIGH": HIGH, "MEDIUM": MEDIUM, "LOW": LOW}[level]
        story.append(Paragraph(f"<b>{index}. {escape(issue)}</b> &nbsp; <font color='{severity_color.hexval()}'><b>[{level}]</b></font> &nbsp; <font color='#64748B'>Line {escape(str(line)) if line is not None else 'not supplied'}</font>", styles["SubHeadX"]))
        story.append(P(finding.get("message")))
        story.append(SH("What error or risky pattern was detected"))
        story.append(P(_technical_explanation(finding, language)))
        story.append(SH("What the code is doing in this area"))
        excerpt = _context(source, line, 3)
        if excerpt:
            story.append(Preformatted(excerpt, styles["CodeX"], maxLineLength=105))
            story.append(P("The line marked with '>' is the reported location. The surrounding lines show the immediate statements and control-flow context. This excerpt is included to help a reviewer understand where the pattern occurs; the detector itself is a configured static check and does not execute the program.", "SmallX"))
        else:
            story.append(P("A source excerpt could not be attached because the report request did not contain source text or a usable line number.", "SmallX"))
        story += [SH("Why this matters"), P(_why_it_matters(finding))]
        recommendation = finding.get("fix_recommendation") or finding.get("recommendation") or finding.get("recommended_fix")
        if recommendation:
            story += [SH("Recommended correction"), P(recommendation)]
        story.append(P("After applying the correction, inspect related callers and repeated patterns elsewhere in the file. Run a regression test for the original behaviour and a negative test for the unsafe or failing input.", "SmallX"))
        if finding.get("best_practice"):
            story += [SH("Relevant good practice"), P(finding.get("best_practice"))]
        if finding.get("corrected_code"):
            story += [SH("Suggested corrected code"), Preformatted(str(finding["corrected_code"])[:6000], styles["CodeX"], maxLineLength=105)]
        story.append(Spacer(1, 5))

    story += [H("4. Remediation roadmap"), P("Apply corrections in priority order. A suggested fix is a starting point and must be adapted to the application's framework, data model, error-handling conventions and tests.")]
    roadmap = [[Paragraph("Order", styles["HeaderCellX"]), Paragraph("Finding", styles["HeaderCellX"]), Paragraph("Recommended action", styles["HeaderCellX"]), Paragraph("How to verify", styles["HeaderCellX"])]]
    for index, finding in enumerate(findings, 1):
        issue = _plain(finding.get("type"), "Code finding")
        action = finding.get("fix_recommendation") or finding.get("recommendation") or "Review and correct the flagged pattern."
        verify = "Add a regression test and rerun the relevant review checks."
        if "sql" in issue.lower(): verify = "Test ordinary and adversarial input; confirm parameter binding is used."
        elif "xss" in issue.lower(): verify = "Test untrusted input and confirm output is safely encoded or sanitized."
        elif "secret" in issue.lower(): verify = "Confirm the value is absent from source and history; rotate exposed credentials."
        roadmap.append([P(f"{index} · { _severity(finding.get('severity')) }", "CellX"), P(f"{issue} (line {finding.get('line', 'n/a')})", "CellX"), P(action, "CellX"), P(verify, "CellX")])
    if len(roadmap) == 1:
        roadmap.append([P("—", "CellX"), P("No findings", "CellX"), P("No rule-triggered remediation was generated.", "CellX"), P("Perform manual review and run the application's tests.", "CellX")])
    _table(story, roadmap, [22*mm, 37*mm, 65*mm, 44*mm])
    story += [SH("Recommended implementation sequence"), P("First, resolve HIGH-severity issues and determine whether credentials or sensitive data have already been exposed. Next, address MEDIUM-severity issues and add tests around the affected branches. Finally, resolve LOW-severity findings and confirm that logging, diagnostics and maintainability remain appropriate for the deployment environment.")]
    story += [H("5. Code quality assessment and validation plan"), P(f"The reported code health score is {health_score}/100 ({health_status}). This is a project-specific heuristic derived from severity deductions; it is not an industry-standard quality metric, security certification or substitute for human review."),
              P("Validation checklist: (1) apply each correction in a controlled change; (2) run unit and integration tests; (3) test expected and unexpected inputs; (4) verify authentication and authorization paths; (5) inspect logs for secrets or personal data; (6) rerun this code review; and (7) obtain a human review before deployment."),
              P("Limitations: the current review uses configured Python and Java checks, including pattern-based static rules. It does not compile or execute the submitted program, perform penetration testing, inspect all runtime configuration or guarantee complete vulnerability coverage. Findings can be false positives, and unreported issues may remain."), P(conclusion)]

    story += [H("Appendix A. Submitted source code"), P("This listing is the source text supplied to the completed review. Line numbers correspond to the submitted text and help locate the contexts shown in the detailed finding analysis. The report preserves the source for traceability; it does not alter or execute it.")]
    if source:
        if len(source) > 100000:
            source = source[:100000] + "\n# Appendix truncated after 100,000 characters."
        numbered = "\n".join(f"{i:>4}  {line}" for i, line in enumerate(source.splitlines(), 1))
        story.append(Preformatted(numbered, styles["CodeX"], maxLineLength=105))
    else:
        story.append(P("Source code was not attached to this report. Include it in the report request to generate a full source appendix."))

    def page_chrome(canvas, document):
        canvas.saveState()
        width, height = A4
        canvas.setStrokeColor(RULE)
        canvas.setLineWidth(.45)
        canvas.line(18*mm, height-13*mm, width-18*mm, height-13*mm)
        canvas.setFont("Helvetica-Bold", 7.5)
        canvas.setFillColor(NAVY)
        canvas.drawString(18*mm, height-10*mm, "AI CODE REVIEW & SECURITY ANALYSIS")
        canvas.setFont("Helvetica", 7)
        canvas.setFillColor(MUTED)
        canvas.drawString(18*mm, 8.5*mm, filename[:70])
        canvas.drawRightString(width-18*mm, 8.5*mm, f"Page {document.page}")
        canvas.restoreState()

    doc.build(story, onFirstPage=page_chrome, onLaterPages=page_chrome)
    return buf.getvalue()
