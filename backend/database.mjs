// Connects to Turso (or a local SQLite file) and keeps its tables up to date.
import { readdir, readFile } from 'node:fs/promises';
import { createClient } from '@libsql/client';

export function openDatabase(env) {
  if (!env.TURSO_DATABASE_URL) throw new Error('Set TURSO_DATABASE_URL and TURSO_AUTH_TOKEN in .env.local.');
  return createClient({ url: env.TURSO_DATABASE_URL, authToken: env.TURSO_AUTH_TOKEN });
}

export const statement = (sql, ...args) => ({ sql, args });

// The few calls the rest of the code needs. Each one is a round trip to the database.
export function createStore(client) {
  const run = (sql, ...args) => client.execute({ sql, args });
  return {
    run,
    all: async (sql, ...args) => (await run(sql, ...args)).rows,
    get: async (sql, ...args) => (await run(sql, ...args)).rows[0] ?? null,
    batch: statements => client.batch(statements, 'write'),   // all of them succeed, or none do
  };
}

// Creates the tables, or adds whatever a newer version needs. Safe to run again at any time.
export async function setupDatabase(client) {
  const folder = new URL('../migrations/', import.meta.url);
  const files = (await readdir(folder)).filter(name => name.endsWith('.sql')).sort();
  const scripts = await Promise.all(files.map(name => readFile(new URL(name, folder), 'utf8')));
  await client.batch(scripts.flatMap(sql => sql.split(/;\s*$/m)).map(sql => sql.trim()).filter(Boolean), 'write');
}
