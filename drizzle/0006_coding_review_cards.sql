CREATE TABLE IF NOT EXISTS coding_review_cards (
    user_id INTEGER NOT NULL REFERENCES users(id),
    card_id TEXT NOT NULL,
    day INTEGER NOT NULL CHECK(day > 0),
    misses INTEGER NOT NULL DEFAULT 1 CHECK(misses >= 0),
    stage INTEGER NOT NULL DEFAULT 0 CHECK(stage BETWEEN 0 AND 3),
    due_day INTEGER,
    reviewed_day INTEGER,
    hint_used INTEGER,
    PRIMARY KEY(user_id, card_id)
);
