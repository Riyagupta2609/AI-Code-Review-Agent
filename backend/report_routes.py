from datetime import date
from typing import Any

from fastapi import APIRouter, HTTPException
from fastapi.responses import Response
from pydantic import BaseModel, Field

from reports.pdf_report_generator import build_report_pdf


router = APIRouter()


class ReportRequest(BaseModel):
    language: str = Field(default="Unspecified", max_length=32)
    filename: str | None = Field(default=None, max_length=180)
    findings: list[dict[str, Any]] = Field(default_factory=list, max_length=500)
    pr_summary: dict[str, Any] = Field(default_factory=dict)
    severity_counts: dict[str, int] = Field(default_factory=dict)
    health_score: int | None = Field(default=None, ge=0, le=100)
    health_status: str | None = Field(default=None, max_length=80)
    source_code: str | None = Field(default=None, max_length=100000)


@router.post("/report")
async def create_review_report(request: ReportRequest):
    """Export the latest dashboard review as a PDF; no analysis is rerun."""
    try:
        report_data = (
            request.model_dump()
            if hasattr(request, "model_dump")
            else request.dict()
        )
        pdf_bytes = build_report_pdf(report_data)
        download_name = f"code_review_report_{date.today().isoformat()}.pdf"
        return Response(
            content=pdf_bytes,
            media_type="application/pdf",
            headers={
                "Content-Disposition": f'attachment; filename="{download_name}"',
                "Cache-Control": "no-store",
            },
        )
    except Exception as error:
        # Do not expose internal exception details to the browser.
        raise HTTPException(
            status_code=500,
            detail="The PDF report could not be generated."
        ) from error
