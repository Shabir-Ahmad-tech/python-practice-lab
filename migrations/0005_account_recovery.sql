CREATE TABLE IF NOT EXISTS account_recovery (
    user_id INTEGER NOT NULL REFERENCES users(id),
    kind TEXT NOT NULL CHECK(kind IN ('code','reset')),
    token TEXT NOT NULL UNIQUE,
    expires INTEGER NOT NULL DEFAULT 0,
    PRIMARY KEY(user_id, kind)
);
