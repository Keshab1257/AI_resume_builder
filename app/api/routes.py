from fastapi import APIRouter, HTTPException, Request

from app.core.rate_limiter import rate_limit
from app.api.schemas import EnhanceRequest, EnhanceResponse, APIResponse
from app.services.section_validator import validate_section_input
from app.services.text_analyzer import analyze_text
from app.services.prompt_builder import build_prompt
from app.services.llm_service import query_model
from app.services.ats_engine import optimize_output


router = APIRouter(prefix="/api/v1")

SUPPORTED_SECTIONS = ["objective", "project", "experience"]


@router.post("/enhance/{section}", response_model=APIResponse)
def enhance_section(
    section: str,
    request_body: EnhanceRequest,
    request: Request
):
    # Rate limiting
    rate_limit(request)

    section = section.lower()

    if section not in SUPPORTED_SECTIONS:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported section. Supported sections: {SUPPORTED_SECTIONS}"
        )

    # Section-aware validation
    validate_section_input(section, request_body.text)

    # Analyze text
    analysis = analyze_text(request_body.text, section)

    # 🏗 Build prompt
    prompt = build_prompt(
        section=section,
        role=request_body.role,
        experience_level=request_body.experience_level,
        cleaned_text=analysis["cleaned_text"],
        mode=analysis["mode"]
    )

    # Model inference
    raw_output = query_model(prompt)

    # ATS optimization
    final_output = optimize_output(
        section,
        raw_output,
        request_body.text
    )

    return {
        "success": True,
        "data": EnhanceResponse(
            section=section,
            enhanced_text=final_output,
            word_count=len(final_output.split()),
            mode_used=analysis["mode"],
            meta={
                "model": "mistral",
                "processing": "local_ollama"
            }
        )
    }
