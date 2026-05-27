from fastapi import APIRouter, Depends
from app.database import get_db

router = APIRouter(prefix="/api/kill-chain", tags=["kill_chain"])

STAGE_ORDER = [
    "reconnaissance", "weaponization", "delivery",
    "exploitation", "installation", "command_and_control", "actions_on_objectives"
]

STAGE_LABELS = {
    "reconnaissance":        "Разведка",
    "weaponization":         "Вооружение",
    "delivery":              "Доставка",
    "exploitation":          "Эксплуатация",
    "installation":          "Закрепление",
    "command_and_control":   "C2",
    "actions_on_objectives": "Цели",
}


@router.get("")
async def kill_chain_overview(db=Depends(get_db)):
    result = []
    for stage in STAGE_ORDER:
        async with db.execute("""
            SELECT technique_id, name, name_ru, tactic, description, url,
                   incident_count, detection_rate
            FROM kill_chain_techniques
            WHERE kill_chain_stage=?
            ORDER BY incident_count DESC
        """, (stage,)) as cur:
            techniques = [dict(r) async for r in cur]

        total_incidents = sum(t["incident_count"] for t in techniques)
        avg_detection = (
            sum(t["detection_rate"] for t in techniques) / len(techniques)
            if techniques else 0
        )
        result.append({
            "stage": stage,
            "label": STAGE_LABELS[stage],
            "technique_count": len(techniques),
            "total_incidents": total_incidents,
            "avg_detection_rate": round(avg_detection, 2),
            "techniques": techniques,
        })
    return result


@router.get("/{stage}")
async def kill_chain_stage(stage: str, db=Depends(get_db)):
    if stage not in STAGE_ORDER:
        from fastapi import HTTPException
        raise HTTPException(400, f"Unknown stage: {stage}")
    async with db.execute("""
        SELECT * FROM kill_chain_techniques
        WHERE kill_chain_stage=? ORDER BY incident_count DESC
    """, (stage,)) as cur:
        techniques = [dict(r) async for r in cur]
    return {
        "stage": stage,
        "label": STAGE_LABELS[stage],
        "techniques": techniques,
    }
