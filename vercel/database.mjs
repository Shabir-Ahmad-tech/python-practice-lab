import { readFile } from 'node:fs/promises';
import { createClient } from '@libsql/client';

export function openDatabase(env) {
  if (!env.TURSO_DATABASE_URL) throw new Error('Set TURSO_DATABASE_URL and TURSO_AUTH_TOKEN in .env.local.');
  return createClient({ url: env.TURSO_DATABASE_URL, authToken: env.TURSO_AUTH_TOKEN });
}

export function dbAdapter(client) {
  return {
    prepare(sql) {
      return { bind(...args) {
        const statement = { sql, args };
        const execute = () => client.execute(statement);
        return {
          statement,
          run: execute,
          async first(field) {
            const row = (await execute()).rows[0];
            return row ? (field ? row[field] : row) : null;
          },
          async all() { return { results: (await execute()).rows }; },
        };
      } };
    },
    batch(statements) { return client.batch(statements.map(item => item.statement), 'write'); },
  };
}

const migrations = ['0000_practice_lab.sql', '0001_learner_accounts.sql', '0002_account_details.sql',
  '0003_owner_reporting.sql', '0004_quiz_results.sql', '0005_account_recovery.sql', '0006_learner_feedback.sql'];

// Creates the tables, or adds whatever a newer version needs. Safe to run again at any time.
export async function setupDatabase(client) {
  const existing = await client.execute("SELECT name FROM sqlite_master WHERE type = 'table' AND name = 'users'");
  const statements = [];
  for (const file of existing.rows.length ? migrations.slice(1) : migrations) {
    const sql = await readFile(new URL('../drizzle/' + file, import.meta.url), 'utf8');
    statements.push(...sql.split('--> statement-breakpoint').map(part => part.trim()));
  }
  await client.batch(statements, 'write');
}
