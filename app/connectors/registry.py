from app.connectors.phase1.rss_cnews import CNewsConnector
from app.connectors.phase1.rss_securitylab import SecurityLabConnector
from app.connectors.phase1.rss_antimalware import AntiMalwareConnector
from app.connectors.phase1.cbr_warnings import CbrWarningsConnector
from app.connectors.base import BaseConnector

_ALL: list[BaseConnector] = [
    CNewsConnector(),
    SecurityLabConnector(),
    AntiMalwareConnector(),
    CbrWarningsConnector(),
]

# Phase 2/3 stubs — disabled by default
_PHASE2_STUBS = [
    {"connector_id": "cbr_stats",   "name_ru": "ЦБ РФ — статистика НПС (HTML)",       "phase": 2, "enabled": 0},
    {"connector_id": "mvd_stats",   "name_ru": "МВД РФ — статистика преступлений",     "phase": 2, "enabled": 0},
    {"connector_id": "pt_reports",  "name_ru": "Positive Technologies — отчёты",        "phase": 2, "enabled": 0},
    {"connector_id": "bizone_blog", "name_ru": "BI.ZONE — аналитика угроз",             "phase": 2, "enabled": 0},
    {"connector_id": "infowatch",   "name_ru": "InfoWatch — утечки данных",             "phase": 2, "enabled": 0},
]

_PHASE3_STUBS = [
    {"connector_id": "telegram",   "name_ru": "Telegram-каналы (@ibsec, @tomhunter…)", "phase": 3, "enabled": 0},
    {"connector_id": "pdf_parser", "name_ru": "PDF-парсер отчётов",                    "phase": 3, "enabled": 0},
    {"connector_id": "nlp_cls",    "name_ru": "NLP-классификатор новостей (ruBERT)",   "phase": 3, "enabled": 0},
]

ALL_STUBS = _PHASE2_STUBS + _PHASE3_STUBS


def get_enabled(max_phase: int = 1) -> list[BaseConnector]:
    return [c for c in _ALL if c.phase <= max_phase]


def get_by_id(connector_id: str) -> BaseConnector | None:
    return next((c for c in _ALL if c.name == connector_id), None)
