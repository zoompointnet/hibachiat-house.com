// Runs first for every request (run_worker_first: true in wrangler.jsonc).
// 1) SEO: www and *.workers.dev 301-redirect to the one canonical host.
// 2) Videos: Workers static assets ignore HTTP Range requests, but iOS Safari
//    needs 206 Partial Content to play MP4, so we slice /assets/video/* here.
// 3) /api/lead: the /book/ quote form posts each quote here before the guest
//    moves on to Acuity, so a lead is kept even if they never finish booking.
//    It is forwarded to env.LEAD_WEBHOOK (e.g. a Google Apps Script web app that
//    appends to a Sheet and emails the owner) when that variable is set.
// Everything else is served straight from static assets.
const CANONICAL_HOST = 'hibachiat-house.com';
const VIDEO_CACHE = 'public, max-age=31536000, immutable';

export default {
  async fetch(request, env, ctx) {
    const url = new URL(request.url);
    if (url.hostname !== CANONICAL_HOST && url.hostname !== 'localhost' && url.hostname !== '127.0.0.1') {
      url.hostname = CANONICAL_HOST;
      url.protocol = 'https:';
      url.port = '';
      return Response.redirect(url.toString(), 301);
    }
    if (url.pathname === '/api/lead') return handleLead(request, env, ctx);
    if (!url.pathname.startsWith('/assets/video/')) return env.ASSETS.fetch(request);

    const res = await env.ASSETS.fetch(request);
    if (res.status !== 200) return res;

    const headers = new Headers(res.headers);
    headers.set('Accept-Ranges', 'bytes');
    headers.set('Cache-Control', VIDEO_CACHE);

    const range = request.headers.get('Range');
    if (!range) return new Response(res.body, { status: 200, headers });

    const buf = await res.arrayBuffer();
    const size = buf.byteLength;
    const m = /^bytes=(\d*)-(\d*)$/.exec(range.trim());
    let start, end;
    if (m && m[1] === '' && m[2] !== '') {          // suffix: bytes=-N
      start = Math.max(0, size - parseInt(m[2], 10));
      end = size - 1;
    } else if (m && m[1] !== '') {                   // bytes=S- or bytes=S-E
      start = parseInt(m[1], 10);
      end = m[2] === '' ? size - 1 : Math.min(parseInt(m[2], 10), size - 1);
    }
    if (start === undefined || start > end || start >= size) {
      headers.set('Content-Range', `bytes */${size}`);
      headers.delete('Content-Length');
      return new Response(null, { status: 416, headers });
    }
    headers.set('Content-Range', `bytes ${start}-${end}/${size}`);
    headers.set('Content-Length', String(end - start + 1));
    return new Response(buf.slice(start, end + 1), { status: 206, headers });
  },
};

const LEAD_KEYS = ['firstName', 'lastName', 'phone', 'email', 'address', 'event', 'allergies',
  'adults', 'kids', 'under3', 'extras', 'total', 'quote', 'page', 'gclid', 'test'];

async function handleLead(request, env, ctx) {
  if (request.method !== 'POST') return new Response('Method not allowed', { status: 405, headers: { Allow: 'POST' } });
  const origin = request.headers.get('Origin') || '';
  if (origin && !/^https:\/\/(www\.)?hibachiat-house\.com$|^http:\/\/(localhost|127\.0\.0\.1)(:\d+)?$/.test(origin)) {
    return new Response('Forbidden', { status: 403 });
  }
  const body = await request.text();
  if (body.length > 8000) return new Response('Too large', { status: 413 });
  let data;
  try { data = JSON.parse(body); } catch (e) { return new Response('Bad JSON', { status: 400 }); }
  const lead = { receivedAt: new Date().toISOString() };
  for (const k of LEAD_KEYS) {
    const v = data[k];
    if (v === undefined || v === null) continue;
    lead[k] = Array.isArray(v) ? v.map(String).join(', ').slice(0, 500) : String(v).slice(0, 500);
  }
  if (!lead.phone && !lead.email) return new Response('Missing contact', { status: 400 });
  lead.country = (request.cf && request.cf.country) || '';
  if (env.LEAD_WEBHOOK) {
    ctx.waitUntil(fetch(env.LEAD_WEBHOOK, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(lead) })
      .catch(err => console.log('lead webhook failed', err && err.message)));
  } else {
    console.log('lead (no LEAD_WEBHOOK set)', JSON.stringify(lead));
  }
  return new Response(null, { status: 204 });
}
