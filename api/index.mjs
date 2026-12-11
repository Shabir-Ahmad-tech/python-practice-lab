// The Vercel function. vercel.json sends every /api/<action> here as ?labAction=<action>.
import { handle } from '../backend/app.mjs';
import { createStore, openDatabase } from '../backend/database.mjs';

export function createApi(env, connect = openDatabase) {
  let db;
  return {
    fetch(request) {
      const { pathname, searchParams } = new URL(request.url);
      const action = searchParams.get('labAction') ?? pathname.split('/').at(-1);
      if (env.TURSO_DATABASE_URL && env.TURSO_AUTH_TOKEN) db ??= createStore(connect(env));
      return handle(action, request, searchParams, db);
    },
  };
}

export default createApi(process.env);
