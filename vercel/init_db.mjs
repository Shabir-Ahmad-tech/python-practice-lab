import { readFile } from 'node:fs/promises';
import { openDatabase } from './database.mjs';

if (!process.env.TURSO_DATABASE_URL || !process.env.TURSO_AUTH_TOKEN) {
  throw new Error('Set TURSO_DATABASE_URL and TURSO_AUTH_TOKEN in .env.local.');
}

const migration = await readFile(new URL('../drizzle/0000_practice_lab.sql', import.meta.url), 'utf8');
const database = openDatabase(process.env);
try {
  const statements = migration.split('--> statement-breakpoint').map(sql => sql.trim());
  const existing = await database.execute("SELECT name FROM sqlite_master WHERE name = 'users'");
  if (existing.rows.length) {
    throw new Error('This database already has a users table. Use a fresh database for first setup.');
  }
  await database.batch(statements, 'write');
  console.log('Classroom tables created.');
} finally {
  database.close();
}
