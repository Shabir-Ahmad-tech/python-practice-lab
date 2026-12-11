// Every address of the API, who may use it, and the code that answers it.
import * as accounts from './accounts.mjs';
import { hasSessionCookie, json, notFound, readObject, RequestError, sessionCookie } from './http.mjs';
import * as learning from './learning.mjs';
import * as owner from './owner.mjs';
import { findUser, sessionDigest } from './security.mjs';

// content: open to everyone, even before a database is set up; the handler checks locked lessons.
// visitor: open to everyone.   member: needs an account.   owner: needs the owner account.
const routes = {
  'GET catalog': ['content', learning.getCatalog],
  'GET lesson': ['content', learning.getLesson],
  'GET quiz': ['content', learning.getQuiz],
  'POST quiz': ['content', learning.gradeQuiz],
  'GET me': ['content', learning.getAccount],

  'POST login': ['visitor', accounts.login],
  'POST signup': ['visitor', accounts.signup],
  'POST recover': ['visitor', accounts.recover],
  'POST logout': ['visitor', accounts.logout],
  'POST problem': ['visitor', learning.reportProblem],

  'POST profile': ['member', accounts.saveProfile],
  'POST avatar': ['member', accounts.saveAvatar],
  'POST password': ['member', accounts.changePassword],
  'POST recovery-code': ['member', accounts.newRecoveryCode],
  'POST delete-account': ['member', accounts.deleteAccount],
  'POST save': ['member', learning.saveWork],
  'POST import': ['member', learning.importWork],
  'POST attempt': ['member', learning.countFailure],
  'POST help': ['member', learning.askForHelp],
  'GET certificate': ['member', learning.getCertificate],
  'POST certificate': ['member', learning.issueCertificate],

  'GET owner': ['owner', owner.getReport],
  'GET owner-picture': ['owner', owner.getPicture],
  'POST owner-reset': ['owner', owner.createResetLink],
  'POST owner-delete': ['owner', owner.deleteLearner],
  'POST owner-resolve': ['owner', owner.resolveHelp],
  'POST owner-problem': ['owner', owner.resolveProblem],
};

async function answer(action, request, params, db) {
  const route = `${request.method} ${action}`;
  if (!Object.hasOwn(routes, route)) throw notFound();
  const [access, handler] = routes[route];
  if (!db && access !== 'content') throw new RequestError(503, 'Account storage is not configured. You can still try the free lessons.');
  const data = request.method === 'POST' ? await readObject(request) : undefined;
  const session = await sessionDigest(request);
  const context = {
    request, params, db, data, session,
    findUser: async () => db ? findUser(db, session) : null,
    async requireUser() {
      const user = await context.findUser();
      if (!user) throw new RequestError(401, 'Sign in first.', 'signin_required');
      return user;
    },
  };
  if (access === 'member' || access === 'owner') {
    context.user = await context.requireUser();
    // Learners get the same answer as for an address that does not exist.
    if (access === 'owner' && !context.user.admin) throw notFound();
  }
  return handler(context);
}

export async function handle(action, request, params, db) {
  try {
    return await answer(action, request, params, db);
  } catch (error) {
    if (!(error instanceof RequestError)) {
      console.error('Request failed', action, error.name);
      return json({ error: 'The account service is temporarily unavailable.' }, 503);
    }
    // An expired session clears its cookie, so the browser stops sending it.
    const expired = error.code === 'signin_required' && hasSessionCookie(request);
    return json({ error: error.message, code: error.code }, error.status, expired ? sessionCookie('') : {});
  }
}
