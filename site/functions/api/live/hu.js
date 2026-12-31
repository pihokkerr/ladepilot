// Live connector status for Hungary, fetched on demand from OTPR (olcsontoltok.hu) and cached for 60 s.
// GET /api/live/hu  ->  {"gen": ISO time, "s": {"HU-<id>": [status per connector]}}
// status codes as in pipeline/build.py: 0 unknown, 1 free, 2 occupied, 3 out of order
const SRC = "https://olcsontoltok.hu/api/chargers/map-catalog/delta";
const CODES = {
  AVAILABLE: 1,
  CHARGING: 2, OCCUPIED: 2, RESERVED: 2, BLOCKED: 2, "IN USE": 2,
  INOPERATIVE: 3, OUTOFORDER: 3, OUT_OF_ORDER: 3, FAULTED: 3, UNAVAILABLE: 3, CLOSED: 3,
};

export async function onRequestGet({ request, waitUntil }) {
  const cache = caches.default;
  const key = new Request(new URL("/api/live/hu", request.url).toString());
  const hit = await cache.match(key);
  if (hit) return hit;

  const res = await fetch(SRC, {
    headers: { "User-Agent": "Ladepilot/1.0 (personal, non-commercial)", Accept: "application/json" },
  });
  if (!res.ok) return new Response(`upstream ${res.status}`, { status: 502 });
  const d = await res.json();
  const s = {};
  for (const ch of d.changes || []) {
    if (ch.id == null) continue;
    const closed = ch.openNow === false;
    s[`HU-${ch.id}`] = (ch.connectors || []).map((c) =>
      closed ? 3 : CODES[String(c.status || "").toUpperCase()] || 0);
  }
  const out = new Response(JSON.stringify({ gen: new Date().toISOString(), s }), {
    headers: { "content-type": "application/json; charset=utf-8", "cache-control": "public, max-age=60" },
  });
  waitUntil(cache.put(key, out.clone()));
  return out;
}
