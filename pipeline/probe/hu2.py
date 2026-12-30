import re
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.launch()
    ctx = b.new_context(viewport={"width": 1300, "height": 900}, geolocation={"latitude": 47.68, "longitude": 17.63}, permissions=["geolocation"],
                        user_agent="Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36", locale="hu-HU")
    pg = ctx.new_page()
    reqs = []
    pg.on("request", lambda r: reqs.append((r.resource_type, r.method, r.url)))
    pg.on("console", lambda m: print("CONSOLE", m.type, m.text[:300]))
    resp = {}
    def on_resp(r):
        if r.request.resource_type in ("xhr", "fetch", "websocket", "other"):
            try: resp[r.url] = (r.status, r.body()[:1500].decode("utf-8", "replace"))
            except Exception: pass
    pg.on("response", on_resp)
    pg.on("websocket", lambda ws: print("WS", ws.url))
    try:
        pg.goto("https://elmob.hu/otpr", timeout=90000, wait_until="domcontentloaded")
    except Exception as e:
        print("ERR", e)
    pg.wait_for_timeout(30000)
    print("TEXT", pg.inner_text("body")[:1500].replace("\n", " | "))
    for t, m, u in reqs:
        if t in ("script", "stylesheet", "font", "image") or "mapbox" in u: continue
        print("REQ", t, m, u[:300])
    for u, (st, body) in resp.items():
        if "mapbox" in u: continue
        print("RESP", st, u[:300], "::", body.replace("\n", " ")[:1200])
    pg.screenshot(path="shot.png")
