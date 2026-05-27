from fastapi import APIRouter, Depends, Query
from app.database import get_db

router = APIRouter(prefix="/api/indicators", tags=["indicators"])


@router.get("/stats")
async def indicator_stats(db=Depends(get_db)):
    async with db.execute("""
        SELECT type, COUNT(*) as cnt FROM indicators GROUP BY type ORDER BY cnt DESC
    """) as cur:
        by_type = {r["type"]: r["cnt"] async for r in cur}

    async with db.execute("SELECT COUNT(*) as n FROM indicators WHERE is_active=1") as cur:
        active = (await cur.fetchone())["n"]

    async with db.execute("""
        SELECT connector_id, COUNT(*) as cnt FROM indicators
        WHERE connector_id IS NOT NULL GROUP BY connector_id ORDER BY cnt DESC
    """) as cur:
        by_source = [{"source": r["connector_id"], "count": r["cnt"]} async for r in cur]

    return {"by_type": by_type, "active": active, "by_source": by_source}


@router.get("")
async def list_indicators(
    db=Depends(get_db),
    type: str | None = Query(None),
    search: str | None = Query(None),
    active_only: bool = Query(False),
    page: int = Query(1, ge=1),
    per_page: int = Query(50, le=500),
):
    where_clauses = []
    params: list = []

    if type:
        where_clauses.append("type=?")
        params.append(type)
    if active_only:
        where_clauses.append("is_active=1")
    if search:
        where_clauses.append("value LIKE ?")
        params.append(f"%{search}%")

    where_sql = ("WHERE " + " AND ".join(where_clauses)) if where_clauses else ""

    async with db.execute(f"SELECT COUNT(*) as n FROM indicators {where_sql}", params) as cur:
        total = (await cur.fetchone())["n"]

    offset = (page - 1) * per_page
    async with db.execute(
        f"SELECT * FROM indicators {where_sql} ORDER BY last_seen DESC LIMIT ? OFFSET ?",
        params + [per_page, offset]
    ) as cur:
        data = [dict(r) async for r in cur]

    # DataTables server-side format
    return {
        "recordsTotal": total,
        "recordsFiltered": total,
        "total": total,
        "page": page,
        "data": data,
    }
