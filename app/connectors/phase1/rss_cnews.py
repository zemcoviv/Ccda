import httpx
import xml.etree.ElementTree as ET
from datetime import datetime
from app.connectors.base import BaseConnector, NormalizedData

def _parse_rss(xml_text: str) -> list[dict]:
    ns = {'content': 'http://purl.org/rss/1.0/modules/content/'}
    try:
        root = ET.fromstring(xml_text)
    except ET.ParseError:
        return []
    items = []
    for item in root.iter('item'):
        title = (item.findtext('title') or '').strip()
        link  = (item.findtext('link')  or '').strip()
        pub   = (item.findtext('pubDate') or '').strip()
        desc  = (item.findtext('description') or '').strip()
        if title:
            items.append({"title": title, "url": link, "published": pub, "summary": desc[:500]})
        if len(items) >= 50:
            break
    return items


SCHEME_KEYWORDS = {
    "ransomware":         ["ransomware", "вымогател", "шифровальщик", "lockbit", "cl0p"],
    "phishing_gosuslugi": ["фишинг", "gosuslugi", "госуслуг", "phishing", "поддельн"],
    "data_breach":        ["утечк", "слив", "база данных", "breach", "leak"],
    "credential_stuff":   ["credential", "stuffing", "пароль", "логин", "брутфорс"],
    "fake_bank_call":     ["звонок", "банк", "мошенник", "вишинг"],
    "bec":                ["bec", "деловая почта", "компромети"],
}

SEVERITY_KEYWORDS = {
    "critical": ["критическ", "масштабн", "миллиард", "млрд", "тысяч жертв"],
    "high":     ["высок", "серьёзн", "миллион", "млн"],
    "medium":   ["средн", "тысяч", "сотни"],
}


def _classify(text: str) -> tuple[str | None, str | None]:
    t = text.lower()
    scheme = next((s for s, kws in SCHEME_KEYWORDS.items() if any(k in t for k in kws)), None)
    severity = next((s for s, kws in SEVERITY_KEYWORDS.items() if any(k in t for k in kws)), "low")
    return scheme, severity


class CNewsConnector(BaseConnector):
    name = "rss_cnews"
    name_ru = "CNews Security (RSS)"
    phase = 1
    ttl_hours = 2

    RSS_URL = "https://www.cnews.ru/inc/rss/news.xml"

    async def fetch_raw(self) -> list[dict]:
        async with httpx.AsyncClient(timeout=15, follow_redirects=True) as client:
            resp = await client.get(self.RSS_URL, headers={"User-Agent": "CyberCrimeAnalytics/1.0"})
            resp.raise_for_status()
        return _parse_rss(resp.text)

    def normalize(self, raw: list[dict]) -> NormalizedData:
        items = []
        for r in raw:
            text = r["title"] + " " + r.get("summary", "")
            scheme, severity = _classify(text)
            items.append({
                "title":        r["title"],
                "url":          r["url"],
                "published":    r.get("published"),
                "summary":      r.get("summary", "")[:500],
                "scheme_tag":   scheme,
                "severity_tag": severity,
            })
        return NormalizedData(news_items=items)
