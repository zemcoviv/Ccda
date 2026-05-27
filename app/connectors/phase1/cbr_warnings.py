"""
ЦБ РФ — предупреждения о нелегальных участниках финансового рынка.
Публичный список без авторизации: https://www.cbr.ru/protection_rights/
"""
import httpx
import re
from datetime import datetime
from app.connectors.base import BaseConnector, NormalizedData

CBR_URL = "https://www.cbr.ru/protection_rights/fraud/"


class CbrWarningsConnector(BaseConnector):
    name = "cbr_warnings"
    name_ru = "ЦБ РФ — предупреждения о мошенниках"
    phase = 1
    ttl_hours = 6

    async def fetch_raw(self) -> list[dict]:
        async with httpx.AsyncClient(timeout=20, follow_redirects=True) as client:
            resp = await client.get(CBR_URL, headers={
                "User-Agent": "Mozilla/5.0 (compatible; CyberCrimeAnalytics/1.0)"
            })
            resp.raise_for_status()
        # Extract domain/URL patterns from the HTML
        text = resp.text
        domains = re.findall(r'(?:href=["\']?|>)((?:https?://)?(?:www\.)?[\w\-]+\.(?:ru|com|org|net|рф)[^\s"\'<>]*)', text)
        items = []
        seen = set()
        for d in domains:
            d = d.strip().rstrip('/')
            if d and d not in seen and "cbr.ru" not in d and len(d) > 5:
                seen.add(d)
                items.append({"value": d, "source_page": CBR_URL, "fetched_at": datetime.utcnow().isoformat()})
        return items[:200]

    def normalize(self, raw: list[dict]) -> NormalizedData:
        indicators = []
        now = datetime.utcnow().isoformat()
        for item in raw:
            val = item["value"]
            itype = "url" if val.startswith("http") else "domain"
            indicators.append({
                "type": itype,
                "value": val,
                "threat_type": "phishing",
                "confidence": 90,
                "source": "ЦБ РФ",
                "first_seen": now,
                "last_seen": now,
            })
        return NormalizedData(indicators=indicators)
