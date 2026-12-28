-- One vehicle per preview. A transaction advances the revision before
-- modifying visits so stale tabs cannot silently overwrite another edit.
CREATE TABLE IF NOT EXISTS vehicle (
  id INTEGER PRIMARY KEY CHECK (id = 1),
  revision INTEGER NOT NULL,
  settings TEXT NOT NULL CHECK (json_valid(settings)),
  updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS visits (
  id TEXT PRIMARY KEY,
  service_date TEXT NOT NULL,
  mileage INTEGER,
  record TEXT NOT NULL CHECK (json_valid(record))
);
CREATE INDEX IF NOT EXISTS visits_by_date ON visits(service_date DESC, mileage DESC);
CREATE VIEW IF NOT EXISTS service_history AS
  SELECT v.id AS visit_id, v.service_date, v.mileage,
         json_extract(v.record, '$.shop') AS provider,
         json_extract(v.record, '$.cost') AS cost,
         json_extract(w.value, '$.part') AS part,
         json_extract(w.value, '$.action') AS action
    FROM visits AS v LEFT JOIN json_each(v.record, '$.work') AS w;
CREATE TABLE IF NOT EXISTS owner_sessions (
  digest TEXT PRIMARY KEY,
  expires INTEGER NOT NULL
);
CREATE TABLE IF NOT EXISTS chat_usage (
  day TEXT PRIMARY KEY,
  requests INTEGER NOT NULL DEFAULT 0
);
