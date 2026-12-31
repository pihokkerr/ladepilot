import json, urllib.request, urllib.parse
H = {"User-Agent": "Ladepilot/1.0 (personal app test)"}
def get(u):
    return json.loads(urllib.request.urlopen(urllib.request.Request(u, headers=H), timeout=30).read())
for q in ["Diófa utca 10, 9171 Győrújfalu", "Diófa utca 10 Győrújfalu"]:
    r = get("https://photon.komoot.io/api/?" + urllib.parse.urlencode({"q": q, "limit": 5}))
    for f in r["features"]:
        p = f["properties"]; print("PHOTON", q, "|", p.get("name"), p.get("street"), p.get("housenumber"), p.get("city"), p.get("type"), f["geometry"]["coordinates"])
    r = get("https://nominatim.openstreetmap.org/search?" + urllib.parse.urlencode({"q": q, "format": "json", "addressdetails": 1, "limit": 5}))
    for x in r:
        print("NOMI", q, "|", x["display_name"], x.get("addresstype"), x["address"].get("house_number"), x["lat"], x["lon"])
# any house numbers on that street in OSM?
ov = "[out:json];area[name='Győrújfalu']->.a;(node(area.a)['addr:street'='Diófa utca'];way(area.a)['addr:street'='Diófa utca'];);out center 50;"
r = get("https://overpass-api.de/api/interpreter?" + urllib.parse.urlencode({"data": ov}))
print("OVERPASS housenumbers on Diófa utca:", sorted(e["tags"].get("addr:housenumber", "?") for e in r["elements"]))
