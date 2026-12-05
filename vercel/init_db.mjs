import { readFile } from 'node:fs/promises';
import { openDatabase } from './database.mjs';

if (!process.env.TURSO_DATABASE_URL || !process.env.TURSO_AUTH_TOKEN) {
  throw new Error('Set TURSO_DATABASE_URL and TURSO_AUTH_TOKEN in .env.local.');
}

const migrations = ['0000_practice_lab.sql', '0001_learner_accounts.sql', '0002_account_details.sql', '0003_owner_reporting.sql', '0004_quiz_results.sql'];
const database = openDatabase(process.env);
try {
  const existing = await database.execute("SELECT name FROM sqlite_master WHERE type = 'table' AND name = 'users'");
  const required = existing.rows.length ? migrations.slice(1) : migrations;
  const statements = [];
  for (const file of required) {
    const sql = await readFile(new URL('../drizzle/' + file, import.meta.url), 'utf8');
    statements.push(...sql.split('--> statement-breakpoint').map(part => part.trim()));
  }
  await database.batch(statements, 'write');
  console.log('Learner account database is ready.');
} finally {
  database.close();
}
