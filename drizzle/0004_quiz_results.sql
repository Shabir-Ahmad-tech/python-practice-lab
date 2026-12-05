CREATE TABLE IF NOT EXISTS quiz_results (
    user_id INTEGER NOT NULL REFERENCES users(id),
    day INTEGER NOT NULL CHECK(day > 0),
    attempts INTEGER NOT NULL CHECK(attempts > 0),
    best_score INTEGER NOT NULL CHECK(best_score BETWEEN 0 AND 15),
    last_score INTEGER NOT NULL CHECK(last_score BETWEEN 0 AND 15),
    updated_at INTEGER NOT NULL,
    PRIMARY KEY(user_id, day)
);
