import re
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={"width": 1300, "height": 900})
    calls = []
    def on_resp(r):
        if r.request.resource_type in ("xhr", "fetch") and not any(x in r.url for x in ["mapbox", "sentry", "google", "analytics"]):
            try: body = r.body()
            except Exception: body = b""
            calls.append((r.status, r.request.method, r.url, len(body), body[:900].decode("utf-8", "replace"), (r.request.post_data or "")[:400], r.headers.get("content-type", "")))
    pg.on("response", on_resp)
    try:
        pg.goto("https://elmob.hu/otpr", timeout=90000, wait_until="domcontentloaded")
    except Exception as e:
        print("ERR", e)
    pg.wait_for_timeout(25000)
    try:
        pg.mouse.move(650, 450); pg.mouse.wheel(0, -500); pg.wait_for_timeout(8000)
    except Exception as e:
        print("ERR2", e)
    for c in calls:
        print("CALL", c[0], c[1], c[2][:300], c[3], "B", c[6], "POST:", c[5], "::", c[4].replace("\n", " ")[:900])
    found = set()
    for u in set(re.findall(r'https://elmob\.hu/[^"\']+\.js', " ".join(c[2] for c in calls) + pg.content())) | {s for s in re.findall(r'src="(/[^"]+\.js)"', pg.content())}:
        full = u if u.startswith("http") else "https://elmob.hu" + u
        try:
            js = pg.request.get(full).text()
            for m in re.findall(r'["\'`]((?:/otpr)?/api/[A-Za-z0-9_\-/{}$.:]+)', js): found.add(m)
        except Exception as e:
            pass
    print("ENDPOINTS", sorted(found))
