"""SQLite schema definitions and constants for BahuBhasha Claim Match."""

SCHEMA = """
CREATE TABLE IF NOT EXISTS texts(
    id INTEGER PRIMARY KEY,
    sentence_id INT NOT NULL,
    lang_code TEXT NOT NULL,
    script TEXT NOT NULL DEFAULT '',
    domain TEXT NOT NULL DEFAULT '',
    source TEXT NOT NULL DEFAULT '',
    split TEXT NOT NULL DEFAULT 'test',
    sentence TEXT NOT NULL,
    text_hash TEXT NOT NULL,
    UNIQUE(sentence_id, lang_code)
);

CREATE TABLE IF NOT EXISTS embeddings(
    text_hash TEXT PRIMARY KEY,
    model TEXT NOT NULL,
    dim INT NOT NULL,
    vector BLOB NOT NULL,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS api_calls(
    id INTEGER PRIMARY KEY,
    ts TEXT DEFAULT CURRENT_TIMESTAMP,
    purpose TEXT NOT NULL,
    n_texts INT NOT NULL,
    latency_ms INT NOT NULL,
    status INT NOT NULL,
    retries INT NOT NULL DEFAULT 0,
    cache_hit INT NOT NULL DEFAULT 0
);

CREATE TABLE IF NOT EXISTS thresholds(
    lang_a TEXT NOT NULL,
    lang_b TEXT NOT NULL,
    threshold REAL NOT NULL,
    dev_metric REAL NOT NULL,
    PRIMARY KEY(lang_a, lang_b)
);

CREATE TABLE IF NOT EXISTS custom_pairs(
    id INTEGER PRIMARY KEY,
    text_a TEXT NOT NULL,
    text_b TEXT NOT NULL,
    label INT NOT NULL,
    type TEXT NOT NULL,
    lang_a TEXT NOT NULL,
    lang_b TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS eval_results(
    run_id TEXT NOT NULL,
    split TEXT NOT NULL,
    metric TEXT NOT NULL,
    lang_a TEXT NOT NULL,
    lang_b TEXT NOT NULL,
    value REAL NOT NULL
);

CREATE TABLE IF NOT EXISTS user_items(
    id INTEGER PRIMARY KEY,
    text TEXT NOT NULL,
    lang TEXT NOT NULL,
    script TEXT NOT NULL DEFAULT '',
    cluster_id INT NOT NULL,
    ts TEXT DEFAULT CURRENT_TIMESTAMP
);
"""
