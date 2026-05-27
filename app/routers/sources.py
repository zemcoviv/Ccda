import asyncio
from fastapi import APIRouter, Depends, HTTPException
from app.database import get_db
from app.connectors.registry import get_by_id, _ALL, ALL_STUBS
from app.config import settings

router = APIRouter(prefix="/api/sources", tags=["sources"])


@router.get("")
async def list_sources(db=Depends(get_db)):
    async with db.execute("SELECT * FROM sources_status ORDER BY phase, connector_id") as cur:
        rows = [dict(r) async for r in cur]

    # Ensure live connectors appear even if not yet registered
    registered = {r["connector_id"] for r in rows}
    for c in _ALL:
        if c.name not in registered:
            rows.append({
                "connector_id": c.name,
                "name_ru": c.name_ru,
                "phase": c.phase,
                "enabled": 1,
                "last_run": None,
                "last_success": None,
                "records_added": 0,
                "error_msg": None,
            })
    rows.sort(key=lambda r: (r["phase"], r["connector_id"]))
    return rows


@router.post("/{connector_id}/refresh")
async def refresh_source(connector_id: str):
    connector = get_by_id(connector_id)
    if not connector:
        raise HTTPException(404, f"Connector '{connector_id}' not found or phase not active")

    async def _run():
        try:
            await connector.run(settings.db_path)
        except Exception as exc:
            print(f"[refresh:{connector_id}] {exc}")

    asyncio.create_task(_run())
    return {"status": "started", "connector_id": connector_id}


@router.get("/news")
async def recent_news(
    db=Depends(get_db),
    limit: int = 50,
    connector_id: str | None = None,
):
    where = "WHERE connector_id=?" if connector_id else ""
    params = [connector_id] if connector_id else []
    async with db.execute(
        f"SELECT * FROM news_items {where} ORDER BY created_at DESC LIMIT ?",
        params + [limit]
    ) as cur:
        return [dict(r) async for r in cur]
