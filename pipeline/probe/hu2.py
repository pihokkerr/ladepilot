import re, json
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.launch()
    for url in ["https://elmob.hu/otpr", "https://olcsontoltok.hu/"]:
        pg = b.new_page(viewport={"width": 1300, "height": 900})
        calls = []
        def on_resp(r, calls=calls):
            if r.request.resource_type in ("xhr", "fetch") or "/api/" in r.url:
                try: body = r.body()
                except Exception: body = b""
                calls.append((r.status, r.request.method, r.url, len(body), body[:700].decode("utf-8", "replace"), (r.request.post_data or "")[:300]))
        pg.on("response", on_resp)
        try:
            pg.goto(url, timeout=60000, wait_until="networkidle"); pg.wait_for_timeout(6000)
            pg.mouse.move(650, 450); pg.mouse.wheel(0, -400); pg.wait_for_timeout(4000)
            pg.mouse.click(650, 450); pg.wait_for_timeout(4000)
        except Exception as e:
            print("ERR", url, e)
        print("######", url, "FINAL", pg.url)
        for c in calls:
            if any(x in c[2] for x in ["mapbox", "google", "sentry", "analytics", "gtm", "fonts"]): continue
            print("CALL", c[0], c[1], c[2][:300], c[3], "B POST:", c[5], "::", c[4].replace("\n", " ")[:700])
        # endpoints in JS bundles
        html = pg.content()
        srcs = re.findall(r'src="([^"]+\.js[^"]*)"', html)
        found = set()
        for s in srcs:
            u = s if s.startswith("http") else url.rstrip("/").rsplit("/otpr", 1)[0] + ("" if s.startswith("/") else "/") + s
            try:
                js = pg.request.get(u).text()
                for m in re.findall(r'["\'`](/api/[A-Za-z0-9_\-/{}$.]+)', js): found.add(m)
            except Exception as e:
                print("JSERR", u, e)
        print("ENDPOINTS", sorted(found)[:80])
        pg.close()
