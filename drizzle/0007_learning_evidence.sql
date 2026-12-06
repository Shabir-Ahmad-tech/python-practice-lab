CREATE TABLE IF NOT EXISTS activity_evidence (
    user_id INTEGER NOT NULL REFERENCES users(id),
    activity TEXT NOT NULL,
    draft_hash TEXT NOT NULL,
    kind TEXT NOT NULL CHECK(kind IN ('sample','tests','local')),
    checks INTEGER NOT NULL,
    hint_used INTEGER NOT NULL,
    updated_at INTEGER NOT NULL,
    PRIMARY KEY(user_id,activity)
);
