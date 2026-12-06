CREATE TABLE IF NOT EXISTS review_cards (
    user_id INTEGER NOT NULL REFERENCES users(id),
    day INTEGER NOT NULL CHECK(day > 0),
    topic INTEGER NOT NULL CHECK(topic >= 0),
    misses INTEGER NOT NULL CHECK(misses > 0),
    stage INTEGER NOT NULL DEFAULT 0 CHECK(stage BETWEEN 0 AND 3),
    due_day INTEGER,
    reviewed_day INTEGER,
    PRIMARY KEY(user_id, day, topic)
);
