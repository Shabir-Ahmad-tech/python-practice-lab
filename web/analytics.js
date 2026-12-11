// Counts page views with Vercel Web Analytics. Pages here are addressed after the #, which the
// script does not follow by itself, so each page is reported by name.
const pages = { path: 'path', lesson: 'lesson', quiz: 'quiz', cheatsheet: 'cheatsheet' };
const simplePages = new Set(['review', 'placement', 'account', 'certificate']);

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

let last;
export function countPage() {
  if (['localhost', '127.0.0.1', '[::1]'].includes(location.hostname)) return;
  const page = pageFor(location.hash);
  if (!page || page.path === last) return;
  last = page.path;
  if (!window.va) {
    window.va = (...call) => { (window.vaq ??= []).push(call); };
    window.va('beforeSend', withoutPrivateParts);
    const script = document.createElement('script');
    script.src = '/_vercel/insights/script.js';
    script.defer = true;
    script.dataset.disableAutoTrack = '1';
    document.head.append(script);
  }
  window.va('pageview', page);
}
