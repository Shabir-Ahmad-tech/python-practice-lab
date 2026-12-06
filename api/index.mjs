import catalog from '../curriculum/catalog.json' with { type: 'json' };
import lessons from '../curriculum/lessons.json' with { type: 'json' };
import quizzes1 from '../curriculum/quizzes-1.json' with { type: 'json' };
import quizzes2 from '../curriculum/quizzes-2.json' with { type: 'json' };
import quizzes3 from '../curriculum/quizzes-3.json' with { type: 'json' };
import reviewMap from '../curriculum/review-map.json' with { type: 'json' };
import { createSiteWorker } from '../backend/site_worker.mjs';
import { dbAdapter, openDatabase } from '../vercel/database.mjs';

const worker = createSiteWorker(catalog, {}, 'X-Forwarded-For', lessons, { ...quizzes1, ...quizzes2, ...quizzes3 }, reviewMap);
const actions = new Set(['me', 'work', 'owner', 'owner-picture', 'catalog', 'lesson', 'certificate', 'profile', 'avatar', 'password',
  'login', 'signup', 'owner-setup', 'logout', 'save', 'import', 'quiz', 'review', 'review-queue']);
export function createVercelApi(env, connect = openDatabase) {
  let database;
  return { async fetch(request) {
    const url = new URL(request.url);
    const originalAction = url.pathname.split('/').at(-1);
    const action = actions.has(originalAction) ? originalAction : url.searchParams.get('labAction');
    if (!actions.has(action)) return Response.json({ error: 'Page not found.' }, { status: 404 });
    const configured = env.TURSO_DATABASE_URL && env.TURSO_AUTH_TOKEN;
    if (configured && action !== 'catalog') database ??= dbAdapter(connect(env));
    url.pathname = `/api/${action}`;
    url.searchParams.delete('labAction');
    return worker.fetch(new Request(url, request), { DB: configured ? database : undefined, ADMIN_SETUP_CODE: env.ADMIN_SETUP_CODE });
  } };
}

export default createVercelApi(process.env);
