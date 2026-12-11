-- Errors that visitors ran into, counted without saying who they were.
CREATE TABLE IF NOT EXISTS site_problems (
    id INTEGER PRIMARY KEY,
    page TEXT NOT NULL,
    message TEXT NOT NULL,
    browser TEXT NOT NULL DEFAULT '',
    total INTEGER NOT NULL DEFAULT 1,
    last_seen INTEGER NOT NULL,
    UNIQUE(page, message)
);
