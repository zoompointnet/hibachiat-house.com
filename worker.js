// Runs only for /assets/video/* (see run_worker_first in wrangler.jsonc).
// Workers static assets ignore HTTP Range requests, but iOS Safari needs
// 206 Partial Content to play MP4 video, so we slice the asset here.
const VIDEO_CACHE = 'public, max-age=31536000, immutable';

export default {
  async fetch(request, env) {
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
