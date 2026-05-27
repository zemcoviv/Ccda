PRAGMA journal_mode=WAL;

-- Cybercrime schemes
CREATE TABLE IF NOT EXISTS schemes (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    name            TEXT NOT NULL UNIQUE,
    name_ru         TEXT NOT NULL,
    category        TEXT NOT NULL,
    description     TEXT,
    total_count     INTEGER DEFAULT 0,
    yoy_change_pct  REAL DEFAULT 0,
    avg_loss_rub    REAL DEFAULT 0,
    updated_at      TEXT DEFAULT (datetime('now'))
);

-- Monthly time-series per scheme
CREATE TABLE IF NOT EXISTS scheme_monthly (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    scheme_id   INTEGER NOT NULL REFERENCES schemes(id) ON DELETE CASCADE,
    year_month  TEXT NOT NULL,
    count       INTEGER DEFAULT 0,
    loss_rub    REAL DEFAULT 0,
    UNIQUE(scheme_id, year_month)
);

-- Incidents
CREATE TABLE IF NOT EXISTS incidents (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    title           TEXT NOT NULL,
    scheme_id       INTEGER REFERENCES schemes(id),
    severity        TEXT NOT NULL CHECK(severity IN ('critical','high','medium','low')),
    status          TEXT NOT NULL CHECK(status IN ('open','investigating','contained','closed')),
    victim_sector   TEXT,
    region          TEXT DEFAULT 'Россия',
    loss_rub        REAL DEFAULT 0,
    detected_at     TEXT NOT NULL,
    closed_at       TEXT,
    source          TEXT,
    connector_id    TEXT,
    ioc_count       INTEGER DEFAULT 0,
    description     TEXT,
    url             TEXT
);

CREATE INDEX IF NOT EXISTS idx_incidents_detected ON incidents(detected_at DESC);
CREATE INDEX IF NOT EXISTS idx_incidents_scheme ON incidents(scheme_id);
CREATE INDEX IF NOT EXISTS idx_incidents_severity ON incidents(severity);

-- Indicators of Compromise
CREATE TABLE IF NOT EXISTS indicators (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    type         TEXT NOT NULL CHECK(type IN ('ip','domain','url','hash','email','phone')),
    value        TEXT NOT NULL UNIQUE,
    threat_type  TEXT,
    confidence   INTEGER DEFAULT 50 CHECK(confidence BETWEEN 0 AND 100),
    tags         TEXT,
    source       TEXT,
    connector_id TEXT,
    first_seen   TEXT,
    last_seen    TEXT,
    is_active    INTEGER DEFAULT 1,
    incident_id  INTEGER REFERENCES incidents(id),
    region       TEXT,
    description  TEXT
);

CREATE INDEX IF NOT EXISTS idx_indicators_type ON indicators(type);
CREATE INDEX IF NOT EXISTS idx_indicators_active ON indicators(is_active);

-- MITRE ATT&CK Kill Chain techniques
CREATE TABLE IF NOT EXISTS kill_chain_techniques (
    id               INTEGER PRIMARY KEY AUTOINCREMENT,
    technique_id     TEXT NOT NULL UNIQUE,
    name             TEXT NOT NULL,
    name_ru          TEXT,
    kill_chain_stage TEXT NOT NULL,
    tactic           TEXT NOT NULL,
    description      TEXT,
    url              TEXT,
    incident_count   INTEGER DEFAULT 0,
    detection_rate   REAL DEFAULT 0,
    mitigations      TEXT
);

CREATE INDEX IF NOT EXISTS idx_kc_stage ON kill_chain_techniques(kill_chain_stage);

-- News items from RSS / scraping
CREATE TABLE IF NOT EXISTS news_items (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    connector_id TEXT NOT NULL,
    title        TEXT NOT NULL,
    url          TEXT UNIQUE,
    published    TEXT,
    summary      TEXT,
    scheme_tag   TEXT,
    severity_tag TEXT,
    raw_json     TEXT,
    created_at   TEXT DEFAULT (datetime('now'))
);

CREATE INDEX IF NOT EXISTS idx_news_connector ON news_items(connector_id);
CREATE INDEX IF NOT EXISTS idx_news_published ON news_items(published DESC);

-- Connector / source status
CREATE TABLE IF NOT EXISTS sources_status (
    connector_id    TEXT PRIMARY KEY,
    name_ru         TEXT,
    phase           INTEGER,
    enabled         INTEGER DEFAULT 1,
    last_run        TEXT,
    last_success    TEXT,
    records_added   INTEGER DEFAULT 0,
    error_msg       TEXT
);

-- HTTP response cache (TTL-based)
CREATE TABLE IF NOT EXISTS fetch_cache (
    key         TEXT PRIMARY KEY,
    data        TEXT NOT NULL,
    fetched_at  TEXT NOT NULL DEFAULT (datetime('now')),
    ttl_hours   INTEGER DEFAULT 24
);
