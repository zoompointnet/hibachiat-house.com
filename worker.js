// Runs first for every request (run_worker_first: true in wrangler.jsonc).
// 1) SEO: www and *.workers.dev 301-redirect to the one canonical host.
// 2) Videos: Workers static assets ignore HTTP Range requests, but iOS Safari
//    needs 206 Partial Content to play MP4, so we slice /assets/video/* here.
// Everything else is served straight from static assets.
const CANONICAL_HOST = 'hibachiat-house.com';
const VIDEO_CACHE = 'public, max-age=31536000, immutable';

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    if (url.hostname !== CANONICAL_HOST && url.hostname !== 'localhost' && url.hostname !== '127.0.0.1') {
      url.hostname = CANONICAL_HOST;
      url.protocol = 'https:';
      url.port = '';
      return Response.redirect(url.toString(), 301);
    }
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
