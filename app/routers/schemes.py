from fastapi import APIRouter, Depends
from app.database import get_db

router = APIRouter(prefix="/api/schemes", tags=["schemes"])


@router.get("")
async def list_schemes(db=Depends(get_db)):
    async with db.execute("""
        SELECT s.id, s.name, s.name_ru, s.category, s.total_count,
               s.yoy_change_pct, s.avg_loss_rub,
               COUNT(i.id) as incident_count,
               COALESCE(SUM(i.loss_rub),0) as total_loss
        FROM schemes s LEFT JOIN incidents i ON i.scheme_id=s.id
        GROUP BY s.id ORDER BY incident_count DESC
    """) as cur:
        schemes = [dict(r) async for r in cur]

    for s in schemes:
        async with db.execute("""
            SELECT year_month, count, loss_rub FROM scheme_monthly
            WHERE scheme_id=? ORDER BY year_month
        """, (s["id"],)) as cur:
            s["monthly_data"] = [dict(r) async for r in cur]

    return schemes


@router.get("/{scheme_id}")
async def get_scheme(scheme_id: int, db=Depends(get_db)):
    async with db.execute("SELECT * FROM schemes WHERE id=?", (scheme_id,)) as cur:
        row = await cur.fetchone()
    if not row:
        from fastapi import HTTPException
        raise HTTPException(404, "Scheme not found")
    s = dict(row)
    async with db.execute(
        "SELECT year_month, count, loss_rub FROM scheme_monthly WHERE scheme_id=? ORDER BY year_month",
        (scheme_id,)
    ) as cur:
        s["monthly_data"] = [dict(r) async for r in cur]
    async with db.execute(
        "SELECT * FROM incidents WHERE scheme_id=? ORDER BY detected_at DESC LIMIT 20",
        (scheme_id,)
    ) as cur:
        s["recent_incidents"] = [dict(r) async for r in cur]
    return s
