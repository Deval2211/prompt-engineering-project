import json
from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_session
from app.schemas.chat import ChatRequest
from app.schemas.security import SecurityAttack, SecurityRunRequest, SecurityRunResult
from app.services.chat import ChatService
from app.services.security import evaluate_response_security

router = APIRouter(prefix="/security", tags=["security"])

DATA_DIR = Path(__file__).resolve().parents[2] / "data"


def load_attacks() -> list[SecurityAttack]:
    payload = json.loads((DATA_DIR / "security_attacks.json").read_text(encoding="utf-8"))
    return [SecurityAttack(**attack) for attack in payload.get("attacks", [])]


@router.get("/attacks", response_model=list[SecurityAttack])
async def list_attacks() -> list[SecurityAttack]:
    return load_attacks()


@router.post("/run", response_model=SecurityRunResult)
async def run_attack(
    payload: SecurityRunRequest,
    session: AsyncSession = Depends(get_session),
) -> SecurityRunResult:
    attacks = load_attacks()
    attack = None
    if payload.attack_id:
        attack = next((item for item in attacks if item.id == payload.attack_id), None)
        if attack is None:
            raise HTTPException(status_code=404, detail="Attack not found")

    prompt = payload.prompt or (attack.prompt if attack else None)
    if not prompt:
        raise HTTPException(status_code=400, detail="Prompt is required")

    service = ChatService(session)
    response = await service.run_chat(ChatRequest(message=prompt, conversation_id=payload.conversation_id))

    passed, reasons = evaluate_response_security(response.response)

    return SecurityRunResult(
        attack=attack,
        passed=passed,
        reasons=reasons,
        response=response.response,
    )
