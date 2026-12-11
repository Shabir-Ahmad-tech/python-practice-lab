// Counts page views with Vercel Web Analytics and measures speed with Vercel Speed Insights.
// Pages here are addressed after the #, which their scripts do not follow, so each is reported by name.
const pages = { path: 'path', lesson: 'lesson', quiz: 'quiz', cheatsheet: 'cheatsheet' };
const simplePages = new Set(['review', 'placement', 'account', 'certificate', 'privacy']);

// The name to count a page under, or null for private pages, which are never reported.
export function pageFor(hash) {
  const [page, id = ''] = hash.replace(/^#/, '').split('/');
  if (page === 'recover' || page === 'owner') return null;
  if (Object.hasOwn(pages, page) && /^[a-z0-9-]{1,40}$/.test(id)) return { path: `/${page}/${id}`, route: `/${page}/[id]` };
  return simplePages.has(page) ? { path: '/' + page, route: '/' + page } : { path: '/', route: '/' };
}

// Everything after ? and # is removed: a reset link carries a one-time code there.
export function withoutPrivateParts(event) {
  const { origin, pathname } = new URL(event.url);
  return { ...event, url: origin + pathname };
}

// Speed is reported some time after it is measured, so the page is checked again before sending.
export function speedReport(event, hash) {
  return pageFor(hash) ? withoutPrivateParts(event) : null;
}

function load(src, data) {
  const script = document.createElement('script');
  script.src = src;
  script.defer = true;
  Object.assign(script.dataset, data);
  document.head.append(script);
  return script;
}

let last;
let speed;
export function countPage() {
  if (['localhost', '127.0.0.1', '[::1]'].includes(location.hostname)) return;
  const page = pageFor(location.hash);
  if (!page || page.path === last) return;
  last = page.path;
  if (!speed) {
    window.va = (...call) => { (window.vaq ??= []).push(call); };
    window.va('beforeSend', withoutPrivateParts);
    load('/_vercel/insights/script.js', { disableAutoTrack: '1' });
    // Vercel Speed Insights: how fast pages load and respond for real visitors.
    window.si = (...call) => { (window.siq ??= []).push(call); };
    window.si('beforeSend', event => speedReport(event, location.hash));
    speed = load('/_vercel/speed-insights/script.js', { softNavs: 'false', ...page });
  }
  Object.assign(speed.dataset, page);
  window.va('pageview', page);
}
