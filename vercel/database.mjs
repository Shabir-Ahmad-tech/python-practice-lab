import { createClient } from '@libsql/client';

export function openDatabase(env) {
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
