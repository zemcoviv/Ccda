import asyncio
import aiosqlite
from pathlib import Path
from app.db.seed import seed_static


async def initialize_database(db_path: str):
    schema = (Path(__file__).parent / "schema.sql").read_text()
    async with aiosqlite.connect(db_path) as db:
        db.row_factory = aiosqlite.Row
        await db.executescript(schema)
        async with db.execute("SELECT COUNT(*) FROM incidents") as cur:
            count = (await cur.fetchone())[0]
        if count == 0:
            await seed_static(db)


if __name__ == "__main__":
    asyncio.run(initialize_database("cybercrime.db"))
