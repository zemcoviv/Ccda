from fastapi import APIRouter, Depends, Query
from app.database import get_db

router = APIRouter(prefix="/api/incidents", tags=["incidents"])


@router.get("")
async def list_incidents(
    db=Depends(get_db),
    severity: str | None = Query(None),
    status: str | None = Query(None),
    scheme_id: int | None = Query(None),
    search: str | None = Query(None),
    page: int = Query(1, ge=1),
    per_page: int = Query(50, le=200),
):
    where_clauses = []
    params: list = []

    if severity:
        where_clauses.append("i.severity=?")
        params.append(severity)
    if status:
        where_clauses.append("i.status=?")
        params.append(status)
    if scheme_id:
        where_clauses.append("i.scheme_id=?")
        params.append(scheme_id)
    if search:
        where_clauses.append("i.title LIKE ?")
        params.append(f"%{search}%")

    where_sql = ("WHERE " + " AND ".join(where_clauses)) if where_clauses else ""

    async with db.execute(
        f"SELECT COUNT(*) as n FROM incidents i {where_sql}", params
    ) as cur:
        total = (await cur.fetchone())["n"]

    offset = (page - 1) * per_page
    async with db.execute(
        f"""SELECT i.*, s.name_ru as scheme_name
            FROM incidents i LEFT JOIN schemes s ON s.id=i.scheme_id
            {where_sql}
            ORDER BY i.detected_at DESC LIMIT ? OFFSET ?""",
        params + [per_page, offset]
    ) as cur:
        data = [dict(r) async for r in cur]

    return {
        "recordsTotal": total,
        "recordsFiltered": total,
        "total": total,
        "page": page,
        "data": data,
    }


@router.get("/{incident_id}")
async def get_incident(incident_id: int, db=Depends(get_db)):
    async with db.execute("""
        SELECT i.*, s.name_ru as scheme_name
        FROM incidents i LEFT JOIN schemes s ON s.id=i.scheme_id
        WHERE i.id=?
    """, (incident_id,)) as cur:
        row = await cur.fetchone()
    if not row:
        from fastapi import HTTPException
        raise HTTPException(404, "Incident not found")
    result = dict(row)
    async with db.execute(
        "SELECT * FROM indicators WHERE incident_id=?", (incident_id,)
    ) as cur:
        result["indicators"] = [dict(r) async for r in cur]
    return result
