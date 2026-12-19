from pathlib import Path
import ast

from fastapi import FastAPI, Form, UploadFile, File, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field

from agents.orchestrator import CodeReviewOrchestrator
from rag.chat_assistant import ConversationalCodeAssistant
from backend.report_routes import router as report_router


app = FastAPI(title="AI Code Review and Security Analysis Agent")
app.include_router(report_router)

BASE_DIR = Path(__file__).resolve().parent.parent
FRONTEND_DIR = BASE_DIR / "frontend"

app.mount(
    "/static",
    StaticFiles(directory=str(FRONTEND_DIR)),
    name="static"
)

orchestrator = CodeReviewOrchestrator()
chat_assistant = None


class ChatRequest(BaseModel):
    question: str
    history: list[dict] = Field(default_factory=list)
    code_context: dict | None = None


def normalize_language(language: str) -> str:
    language = language.strip().lower()
    if language == "python":
        return "Python"
    if language == "java":
        return "Java"
    raise HTTPException(
        status_code=400,
        detail="Unsupported language. Choose Python or Java."
    )


def validate_source(code: str, language: str):
    if not code or not code.strip():
        return False, "Please enter or upload some code."

    if language == "Python":
        try:
            ast.parse(code)
            return True, "Python syntax validation successful."
        except SyntaxError as error:
            return False, (
                f"Python syntax error on line {error.lineno}: {error.msg}"
            )

    if language == "Java":
        if "class " not in code and "interface " not in code:
            return False, "Java class or interface declaration not found."
        if code.count("{") != code.count("}"):
            return False, "Java braces are not balanced."
        return True, "Basic Java structure validation successful."

    return False, "Unsupported programming language."


def calculate_health_score(findings):
    """Project-defined heuristic score; not an industry-standard rating."""
    score = 100
    deductions = {"HIGH": 20, "MEDIUM": 10, "LOW": 5}

    for finding in findings:
        severity = finding.get("severity", "LOW").upper()
        score -= deductions.get(severity, 0)

    score = max(0, min(100, score))
    if score >= 90:
        status = "Excellent"
    elif score >= 75:
        status = "Good"
    elif score >= 50:
        status = "Needs Improvement"
    else:
        status = "Poor"

    return score, status


def count_severities(findings):
    counts = {"HIGH": 0, "MEDIUM": 0, "LOW": 0}
    for finding in findings:
        severity = finding.get("severity", "LOW").upper()
        if severity in counts:
            counts[severity] += 1
    return counts


@app.get("/")
async def home():
    return FileResponse(str(FRONTEND_DIR / "index.html"))


@app.post("/validate")
async def validate_code(
    language: str = Form("Python"),
    code: str = Form(""),
    file: UploadFile = File(None)
):
    selected_language = normalize_language(language)

    if file is not None and file.filename:
        filename = file.filename.lower()
        if filename.endswith(".py"):
            selected_language = "Python"
        elif filename.endswith(".java"):
            selected_language = "Java"
        else:
            raise HTTPException(
                status_code=400,
                detail="Only .py and .java files are supported."
            )

        try:
            code = (await file.read()).decode("utf-8")
        except UnicodeDecodeError:
            raise HTTPException(
                status_code=400,
                detail="Unable to read the uploaded file as UTF-8."
            )

    valid, message = validate_source(code, selected_language)
    return {
        "success": valid,
        "message": message,
        "language": selected_language,
        "code": code,
        "filename": file.filename if file else None
    }


@app.post("/analyze")
async def analyze_code(
    code: str = Form(...),
    language: str = Form("Python")
):
    selected_language = normalize_language(language)

    if not code or not code.strip():
        raise HTTPException(
            status_code=400,
            detail="Please provide code for analysis."
        )

    if selected_language == "Python":
        try:
            ast.parse(code)
        except SyntaxError as error:
            raise HTTPException(
                status_code=400,
                detail=f"Python syntax error on line {error.lineno}: {error.msg}"
            )

    try:
        findings = orchestrator.analyze(code, selected_language)
        pr_summary = orchestrator.generate_pr_summary(
            findings,
            selected_language
        )
        health_score, health_status = calculate_health_score(findings)
        severity_counts = count_severities(findings)

        return {
            "success": True,
            "language": selected_language,
            "total_findings": len(findings),
            "findings": findings,
            "pr_summary": pr_summary,
            "severity_counts": severity_counts,
            "health_score": health_score,
            "health_status": health_status
        }

    except HTTPException:
        raise
    except Exception as error:
        print("Code analysis error:", str(error))
        raise HTTPException(
            status_code=500,
            detail="An error occurred during code analysis."
        )


@app.post("/chat")
async def chat(request: ChatRequest):
    global chat_assistant

    if not request.question or not request.question.strip():
        raise HTTPException(
            status_code=400,
            detail="Please enter a question."
        )

    try:
        if chat_assistant is None:
            chat_assistant = ConversationalCodeAssistant()

        response = chat_assistant.chat(
            question=request.question,
            history=request.history,
            code_context=request.code_context
        )

        return {
            "success": True,
            "answer": response["answer"],
            "sources": response["sources"]
        }

    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))
    except Exception as error:
        print("Conversational assistant error:", str(error))
        raise HTTPException(
            status_code=502,
            detail="Unable to generate a response. Please try again."
        )


@app.get("/health")
async def health_check():
    return {
        "status": "running",
        "application": "AI Code Review and Security Analysis Agent"
    }
