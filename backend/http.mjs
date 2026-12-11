// Reading requests and writing responses.

export const daySeconds = 24 * 60 * 60;
export const epoch = () => Math.floor(Date.now() / 1000);
export const utcDay = seconds => new Date(seconds * 1000).toISOString().slice(0, 10);

const sessionAge = 30 * daySeconds;
const maxBody = 512000;
const baseHeaders = { 'Cache-Control': 'no-store', 'X-Content-Type-Options': 'nosniff', 'Referrer-Policy': 'no-referrer' };

export class RequestError extends Error {
  constructor(status, message, code) {
    super(message);
    this.status = status;
    this.code = code;
  }
}

export const notFound = (message = 'Page not found.') => new RequestError(404, message);

export const json = (body, status = 200, headers = {}) => Response.json(body, { status, headers: { ...baseHeaders, ...headers } });

export const image = (bytes, type) => new Response(bytes, {
  headers: { ...baseHeaders, 'Content-Type': type, 'Cross-Origin-Resource-Policy': 'same-origin' },
});

// For content that is the same for everyone. Browsers check for a new version each time (a small
// request when nothing changed), and the hosting network keeps a copy until the next deployment.
export function publicJson(request, { body, tag }) {
  const headers = {
    ...baseHeaders, 'Content-Type': 'application/json', ETag: `"${tag}"`,
    'Cache-Control': 'public, max-age=0, s-maxage=31536000, must-revalidate',
  };
  if (request.headers.get('If-None-Match')?.includes(tag)) return new Response(null, { status: 304, headers });
  return new Response(body, { headers });
}

// An empty value removes the cookie.
export const sessionCookie = value => ({
  'Set-Cookie': `pythonlab=${value}; Path=/; Max-Age=${value ? sessionAge : 0}; HttpOnly; Secure; SameSite=Strict`,
});
export const sessionExpiry = () => epoch() + sessionAge;
export const hasSessionCookie = request => /(?:^|;\s*)pythonlab=/.test(request.headers.get('Cookie') ?? '');
export const sessionToken = request => request.headers.get('Cookie')?.match(/(?:^|;\s*)pythonlab=([a-f0-9]{64})(?:;|$)/)?.[1];

// Reads a JSON object, and only from this site's own pages.
export async function readObject(request) {
  const origin = request.headers.get('Origin');
  if ((origin && origin !== new URL(request.url).origin) || ['cross-site', 'same-site'].includes(request.headers.get('Sec-Fetch-Site'))) {
    throw new RequestError(403, 'Open this page directly before trying again.');
  }
  if (!request.headers.get('Content-Type')?.toLowerCase().startsWith('application/json')) throw new RequestError(415, 'Send JSON.');
  if (Number(request.headers.get('Content-Length')) > maxBody) throw new RequestError(400, 'The request is too large.');
  let body;
  try {
    const text = await request.text();
    if (text.length > maxBody) throw new Error('too large');
    body = JSON.parse(text);
  } catch { throw new RequestError(400, 'Send a valid JSON object.'); }
  if (!body || typeof body !== 'object' || Array.isArray(body)) throw new RequestError(400, 'Send a JSON object.');
  return body;
}
