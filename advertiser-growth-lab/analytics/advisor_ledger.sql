PRAGMA foreign_keys=ON;
CREATE TABLE IF NOT EXISTS meta (key TEXT PRIMARY KEY, value TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS recommendation (
 id TEXT PRIMARY KEY,
 payload TEXT NOT NULL,
 payload_hash TEXT NOT NULL,
 status TEXT NOT NULL CHECK(status IN ('PROPOSED','REVIEWED','PLAN_DRAFTED','SIMULATION_CHECKED','DEFERRED','CLOSED_NO_ACTION')),
 revision INTEGER NOT NULL CHECK(revision>=0),
 spend_authorized INTEGER NOT NULL DEFAULT 0 CHECK(spend_authorized=0)
);
CREATE TABLE IF NOT EXISTS action_event (
 id INTEGER PRIMARY KEY AUTOINCREMENT,
 recommendation_id TEXT NOT NULL REFERENCES recommendation(id),
 revision INTEGER NOT NULL CHECK(revision>0),
 from_status TEXT NOT NULL,
 to_status TEXT NOT NULL,
 actor_label TEXT NOT NULL,
 evidence_note TEXT NOT NULL,
 created_at_utc TEXT NOT NULL,
 previous_hash TEXT NOT NULL,
 event_hash TEXT NOT NULL,
 UNIQUE(recommendation_id,revision)
);
