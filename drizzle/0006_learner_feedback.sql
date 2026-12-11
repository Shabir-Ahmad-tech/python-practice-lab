CREATE TABLE IF NOT EXISTS exercise_failures (
    user_id INTEGER NOT NULL REFERENCES users(id),
    activity TEXT NOT NULL,
    failures INTEGER NOT NULL DEFAULT 1,
    PRIMARY KEY(user_id, activity)
);
--> statement-breakpoint
CREATE TABLE IF NOT EXISTS help_requests (
    id INTEGER PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id),
    activity TEXT NOT NULL,
    message TEXT NOT NULL,
    code TEXT NOT NULL DEFAULT '',
    created_at INTEGER NOT NULL,
    resolved INTEGER NOT NULL DEFAULT 0
);
--> statement-breakpoint
CREATE INDEX IF NOT EXISTS help_requests_open ON help_requests(resolved, created_at);
--> statement-breakpoint
CREATE INDEX IF NOT EXISTS help_requests_by_account ON help_requests(user_id, created_at);
