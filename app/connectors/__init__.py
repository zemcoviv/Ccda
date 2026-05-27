import asyncio
import aiosqlite
from app.connectors.registry import get_enabled, ALL_STUBS
from app.config import settings


async def _register_stubs(db_path: str):
    async with aiosqlite.connect(db_path) as db:
        for stub in ALL_STUBS:
            await db.execute(
                "INSERT OR IGNORE INTO sources_status(connector_id,name_ru,phase,enabled)"
                " VALUES(?,?,?,?)",
                (stub["connector_id"], stub["name_ru"], stub["phase"], stub["enabled"])
            )
        await db.commit()


async def start_background_fetchers(db_path: str):
    await _register_stubs(db_path)
    connectors = get_enabled(settings.max_phase)

    async def _run(connector):
        try:
            await connector.run(db_path)
        except Exception as exc:
            print(f"[connector:{connector.name}] error: {exc}")

    for c in connectors:
        asyncio.create_task(_run(c))
