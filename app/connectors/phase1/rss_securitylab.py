import httpx
from app.connectors.phase1.rss_cnews import _classify, _parse_rss
from app.connectors.base import BaseConnector, NormalizedData


class SecurityLabConnector(BaseConnector):
    name = "rss_securitylab"
    name_ru = "SecurityLab.ru (RSS)"
    phase = 1
    ttl_hours = 2

    RSS_URL = "https://www.securitylab.ru/rss/news.xml"

    async def fetch_raw(self) -> list[dict]:
        async with httpx.AsyncClient(timeout=15, follow_redirects=True) as client:
            resp = await client.get(self.RSS_URL, headers={"User-Agent": "CyberCrimeAnalytics/1.0"})
            resp.raise_for_status()
        return _parse_rss(resp.text)

    def normalize(self, raw: list[dict]) -> NormalizedData:
        items = []
        for r in raw:
            scheme, severity = _classify(r["title"] + " " + r.get("summary", ""))
            items.append({
                "title": r["title"], "url": r["url"],
                "published": r.get("published"),
                "summary": r.get("summary", "")[:500],
                "scheme_tag": scheme, "severity_tag": severity,
            })
        return NormalizedData(news_items=items)
