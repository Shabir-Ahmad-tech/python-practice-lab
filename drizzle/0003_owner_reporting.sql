CREATE TABLE IF NOT EXISTS account_events (
    id INTEGER PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id),
    kind TEXT NOT NULL CHECK(kind IN ('signup','login','completion')),
    occurred_at INTEGER NOT NULL,
    activity TEXT
);
--> statement-breakpoint
CREATE INDEX IF NOT EXISTS account_events_by_time ON account_events(occurred_at, kind);
--> statement-breakpoint
CREATE INDEX IF NOT EXISTS account_events_by_account ON account_events(user_id, kind, occurred_at);
--> statement-breakpoint
CREATE UNIQUE INDEX IF NOT EXISTS account_events_first_completion
    ON account_events(user_id, activity) WHERE kind = 'completion';
--> statement-breakpoint
CREATE INDEX IF NOT EXISTS learning_days_by_date ON learning_days(day, user_id);
