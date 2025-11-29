from fastapi import APIRouter, HTTPException
from app.agent.agent_runner import run_evaluation, fetch_reports

router = APIRouter()

@router.post("/analyze")
async def analyze(payload: dict):
    input_text = payload.get("input_text")

    if not input_text:
        raise HTTPException(status_code=400, detail="input_text is required")

    result = await run_evaluation(input_text)
    return {"status": "success", "result": result}


@router.get("/reports")
async def get_reports():
    return fetch_reports()
