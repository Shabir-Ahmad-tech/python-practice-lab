import course from '../web/course.json' with { type: 'json' };
import { createSiteWorker } from '../site_worker.mjs';
import { dbAdapter, openDatabase } from '../vercel/database.mjs';

const worker = createSiteWorker(course, {}, 'X-Forwarded-For');
const actions = new Set(['me', 'work', 'class', 'login', 'signup', 'owner-setup', 'logout', 'invite', 'join', 'save', 'import', 'submit']);
export function createVercelApi(env, connect = openDatabase) {
  let database;
  return { async fetch(request) {
    const url = new URL(request.url);
    const originalAction = url.pathname.split('/').at(-1);
    const action = actions.has(originalAction) ? originalAction : url.searchParams.get('labAction');
    if (!actions.has(action)) return Response.json({ error: 'Page not found.' }, { status: 404 });
    const configured = env.TURSO_DATABASE_URL && env.TURSO_AUTH_TOKEN;
    if (!configured) {
      return action === 'me' && request.method === 'GET'
        ? Response.json({ user: null }, { headers: { 'Cache-Control': 'no-store' } })
        : Response.json({ error: 'Classroom storage is not configured. You can still practice as a guest.' }, { status: 503 });
    }
    database ??= dbAdapter(connect(env));
    url.pathname = `/api/${action}`;
    url.search = '';
    return worker.fetch(new Request(url, request), { DB: database, ADMIN_SETUP_CODE: env.ADMIN_SETUP_CODE });
  } };
}

export default createVercelApi(process.env);
