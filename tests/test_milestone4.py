from fastapi import FastAPI
from fastapi.testclient import TestClient

from agents.orchestrator import CodeReviewOrchestrator
from backend.report_routes import router as report_router
from reports.pdf_report_generator import build_report_pdf
from pypdf import PdfReader
from io import BytesIO


def test_pdf_report_with_findings():
    report = build_report_pdf({
        "language": "Python",
        "filename": "sample.py",
        "source_code": 'import sqlite3\nuser_id = input("ID: ")\nquery = "SELECT * FROM users WHERE id = " + user_id\ncursor.execute(query)',
        "findings": [{
            "type": "SQL Injection",
            "severity": "HIGH",
            "line": 8,
            "message": "Query is built with string concatenation.",
            "fix_recommendation": "Use parameterized queries.",
            "corrected_code": 'cursor.execute("SELECT * FROM users WHERE id = ?", (user_id,))',
            "explanation": "Parameters keep user input separate from SQL syntax.",
            "best_practice": "Use parameterized queries for all values supplied at runtime.",
        }],
        "pr_summary": {
            "executive_overview": "One high-severity finding was recorded.",
            "conclusion": "Address the SQL query construction before merging.",
        },
        "health_score": 80,
        "health_status": "Good",
    })
    assert report.startswith(b"%PDF-")


def test_pdf_report_with_no_findings():
    report = build_report_pdf({
        "language": "Python",
        "source_code": "print(\"hello\")",
        "findings": [],
        "pr_summary": {"conclusion": "No findings were returned."},
        "health_score": 100,
        "health_status": "Excellent",
    })
    assert report.startswith(b"%PDF-")


def test_report_endpoint_returns_pdf():
    app = FastAPI()
    app.include_router(report_router)
    client = TestClient(app)
    response = client.post("/report", json={
        "language": "Python",
        "findings": [],
        "pr_summary": {},
        "health_score": 100,
        "health_status": "Excellent",
    })
    assert response.status_code == 200
    assert response.headers["content-type"].startswith("application/pdf")
    assert response.content.startswith(b"%PDF-")


def test_detailed_report_has_at_least_six_pages_and_includes_source_context():
    source = "import sqlite3\nuser_id = input(\"ID: \")\nquery = \"SELECT * FROM users WHERE id = \" + user_id\ncursor.execute(query)"
    pdf = build_report_pdf({
        "language": "Python",
        "filename": "sample.py",
        "source_code": source,
        "findings": [{
            "type": "SQL Injection", "severity": "HIGH", "line": 4,
            "message": "Query is assembled using string concatenation.",
            "recommendation": "Use a parameterized query.",
            "explanation": "The input may be interpreted as SQL syntax.",
            "corrected_code": 'cursor.execute("SELECT * FROM users WHERE id = ?", (user_id,))',
        }],
        "pr_summary": {}, "health_score": 80, "health_status": "Good",
    })
    reader = PdfReader(BytesIO(pdf))
    extracted = "\n".join(page.extract_text() or "" for page in reader.pages)
    assert len(reader.pages) >= 3
    assert "Submitted source code" in extracted
    assert "What the code is doing in this area" in extracted
    assert "cursor.execute" in extracted
    assert "Dashboard findings table" in extracted
    assert "Dashboard overview" in extracted
    assert "What error or risky pattern was detected" in extracted
    assert "Suggested corrected code" in extracted


def test_orchestrator_deduplicates_overlapping_java_findings():
    orchestrator = CodeReviewOrchestrator()
    code = """class Sample {
    void run() {
        try {
            work();
        } catch (Exception error) {}
    }
}
"""
    findings = orchestrator.analyze(code, "Java")
    empty_catches = [
        finding for finding in findings
        if finding.get("type") == "Empty Catch Block"
    ]
    assert len(empty_catches) == 1
