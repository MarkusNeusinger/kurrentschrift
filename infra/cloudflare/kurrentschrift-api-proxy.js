export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    const targetPath = url.pathname.replace(/^\/api/, '');
    const targetUrl = `https://api.kurrentschrift.ink${targetPath}${url.search}`;
    const headers = new Headers(request.headers);
    headers.delete('host');
    // Cloudflare's verdict on the caller travels in X-Verified-Bot-Category,
    // which the zone's Transform Rule sets from cf.verified_bot_category and
    // removes when there is none. A Worker subrequest skips the zone's
    // Transform Rules, so whatever the incoming request carried would be
    // forwarded as is, a value the client wrote itself included. Deleted, so
    // the apex path reads as unverified by construction; so are the hop
    // headers the site's nginx puts on its own trip to /seo-proxy (the copied
    // verdict, live/synthetic and the hop proof), which the API believes on
    // that path only (docs/proposals/statistik-seite.md §3).
    headers.delete('X-Verified-Bot-Category');
    headers.delete('X-Prerender-Bot-Category');
    headers.delete('X-Prerender-Source');
    headers.delete('X-Prerender-Proof');
    headers.delete('X-Hop-Id');
    // The API's origin gate (api/origin_gate.py) admits only requests that
    // carry the secret Cloudflare stamps at the edge. A Worker subrequest to
    // the same zone skips the zone's Transform Rules, so the Worker stamps the
    // header itself from its secret binding (unset binding = nothing stamped).
    // Delete first: the headers are cloned from the incoming request, so
    // without this a caller could supply its own X-Origin-Secret and have it
    // forwarded whenever the binding is unset — which would also make an
    // unarmed /health probe report a false `off-seen` and corrupt the one
    // measurement the rollout depends on.
    headers.delete('X-Origin-Secret');
    if (env.ORIGIN_SECRET) headers.set('X-Origin-Secret', env.ORIGIN_SECRET);
    return fetch(targetUrl, {
      method: request.method,
      headers,
      body: request.method !== 'GET' && request.method !== 'HEAD' ? request.body : null,
      redirect: 'manual',
    });
  },
};
