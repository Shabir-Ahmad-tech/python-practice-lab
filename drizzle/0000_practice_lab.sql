CREATE TABLE users (
    id INTEGER PRIMARY KEY, username TEXT COLLATE NOCASE UNIQUE NOT NULL,
    password TEXT NOT NULL, admin INTEGER NOT NULL DEFAULT 0, joined INTEGER NOT NULL DEFAULT 0
);
--> statement-breakpoint
CREATE UNIQUE INDEX one_admin ON users(admin) WHERE admin = 1;
--> statement-breakpoint
CREATE TABLE sessions (
    token TEXT PRIMARY KEY, user_id INTEGER NOT NULL REFERENCES users(id), expires INTEGER NOT NULL
);
--> statement-breakpoint
CREATE INDEX session_expires ON sessions(expires);
--> statement-breakpoint
CREATE TABLE settings (name TEXT PRIMARY KEY, value TEXT NOT NULL);
--> statement-breakpoint
CREATE TABLE work (
    user_id INTEGER NOT NULL REFERENCES users(id), activity TEXT NOT NULL,
    draft TEXT NOT NULL DEFAULT '', status TEXT NOT NULL DEFAULT '',
    class_status TEXT NOT NULL DEFAULT '', submitted TEXT NOT NULL DEFAULT '',
    PRIMARY KEY(user_id, activity)
);
--> statement-breakpoint
CREATE TABLE attempt_windows (client TEXT PRIMARY KEY, period INTEGER NOT NULL, attempts INTEGER NOT NULL);
