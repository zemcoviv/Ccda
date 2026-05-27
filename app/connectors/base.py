from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import datetime
import json
import aiosqlite


@dataclass
class NormalizedData:
    news_items: list[dict] = field(default_factory=list)
    indicators: list[dict] = field(default_factory=list)
    incidents: list[dict] = field(default_factory=list)


class BaseConnector(ABC):
    name: str = "base"
    name_ru: str = "Базовый коннектор"
    phase: int = 1
    enabled: bool = True
    ttl_hours: int = 2

    @abstractmethod
    async def fetch_raw(self) -> list[dict]:
        ...

    @abstractmethod
    def normalize(self, raw: list[dict]) -> NormalizedData:
        ...

    async def _is_cache_valid(self, db: aiosqlite.Connection) -> tuple[bool, list]:
        async with db.execute(
            "SELECT data, fetched_at, ttl_hours FROM fetch_cache WHERE key=?",
            (self.name,)
        ) as cur:
            row = await cur.fetchone()
        if not row:
            return False, []
        age = (datetime.utcnow() - datetime.fromisoformat(row["fetched_at"])).total_seconds() / 3600
        if age < self.ttl_hours:
            return True, json.loads(row["data"])
        return False, []

    async def _save_cache(self, db: aiosqlite.Connection, data: list):
        await db.execute(
            "INSERT OR REPLACE INTO fetch_cache(key, data, fetched_at, ttl_hours) VALUES(?,?,?,?)",
            (self.name, json.dumps(data, ensure_ascii=False),
             datetime.utcnow().isoformat(), self.ttl_hours)
        )

    async def run(self, db_path: str) -> int:
        now = datetime.utcnow().isoformat()
        records = 0
        try:
            async with aiosqlite.connect(db_path) as db:
                db.row_factory = aiosqlite.Row
                cached, cached_data = await self._is_cache_valid(db)
                raw = cached_data if cached else await self.fetch_raw()
                if not cached:
                    await self._save_cache(db, raw)

                data = self.normalize(raw)
                records = await self._upsert(db, data)
                await db.execute(
                    "INSERT OR REPLACE INTO sources_status"
                    "(connector_id,name_ru,phase,enabled,last_run,last_success,records_added,error_msg)"
                    " VALUES(?,?,?,?,?,?,?,NULL)",
                    (self.name, self.name_ru, self.phase, 1, now, now, records)
                )
                await db.commit()
        except Exception as exc:
            async with aiosqlite.connect(db_path) as db:
                await db.execute(
                    "INSERT OR REPLACE INTO sources_status"
                    "(connector_id,name_ru,phase,enabled,last_run,error_msg)"
                    " VALUES(?,?,?,?,?,?)",
                    (self.name, self.name_ru, self.phase, 1, now, str(exc)[:500])
                )
                await db.commit()
            raise
        return records

    async def _upsert(self, db: aiosqlite.Connection, data: NormalizedData) -> int:
        count = 0
        for item in data.news_items:
            try:
                await db.execute(
                    "INSERT OR IGNORE INTO news_items"
                    "(connector_id,title,url,published,summary,scheme_tag,severity_tag,raw_json)"
                    " VALUES(?,?,?,?,?,?,?,?)",
                    (self.name, item.get("title",""), item.get("url"),
                     item.get("published"), item.get("summary"),
                     item.get("scheme_tag"), item.get("severity_tag"),
                     json.dumps(item, ensure_ascii=False))
                )
                count += 1
            except Exception:
                pass
        for ind in data.indicators:
            try:
                await db.execute(
                    "INSERT OR IGNORE INTO indicators"
                    "(type,value,threat_type,confidence,source,connector_id,first_seen,last_seen,is_active)"
                    " VALUES(?,?,?,?,?,?,?,?,1)",
                    (ind["type"], ind["value"], ind.get("threat_type"),
                     ind.get("confidence", 60), ind.get("source", self.name),
                     self.name, ind.get("first_seen"), ind.get("last_seen"))
                )
                count += 1
            except Exception:
                pass
        return count
