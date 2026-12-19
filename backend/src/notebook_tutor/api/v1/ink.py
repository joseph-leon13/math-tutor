"""Read one line without grading. The student confirms the reading before /check."""

from fastapi import APIRouter

from notebook_tutor.api.deps import GatewayDep
from notebook_tutor.ink_cleanup import normalize_latex, reading_flags
from notebook_tutor.schemas.ink import InkRequest, InkResponse

router = APIRouter(tags=["ink"])


@router.post("/ink")
async def read_ink(request: InkRequest, gateway: GatewayDep) -> InkResponse:
    host, raw, confidence = await gateway.recognize_formula(request.image_base64)
    return reading(request, host, raw, confidence)


@router.post("/ink/alternatives")
async def alternative(request: InkRequest, gateway: GatewayDep) -> InkResponse:
    host, raw = await gateway.alternate_formula(request.image_base64)
    return reading(request, host, raw, None)


def reading(request: InkRequest, host: str, raw: str, confidence: float | None) -> InkResponse:
    normalized = normalize_latex(raw)
    flags = reading_flags(normalized, request.problem.kind)
    return InkResponse(
        raw_latex=raw,
        normalized_latex=normalized,
        confidence=confidence,
        backend_id=host,
        flags=flags,
        needs_confirmation=bool(flags),
    )
