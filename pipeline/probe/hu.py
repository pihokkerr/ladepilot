import json, urllib.request, gzip, collections, sys
sys.path.insert(0, "pipeline")
import build
doc = build.fetch_hu()
cs = doc["chargers"]
print("TOP", list(doc.keys()), len(cs))
keys = collections.Counter(k for c in cs for k in c.keys())
print("CKEYS", keys.most_common())
sk = collections.Counter(k for c in cs for s in (c.get("schedule") or []) for k in s.keys())
print("SCHEDKEYS", sk.most_common())
n_at = sum(1 for c in cs if any(s.get("at") for s in (c.get("schedule") or [])))
n_price = sum(1 for c in cs if any(s.get("price") is not None for s in (c.get("schedule") or [])))
print("with at:", n_at, "with price:", n_price)
ops, sites = build.build_hu(doc)
priced = collections.Counter(); total = collections.Counter()
for s in sites:
    total[ops[s[2]]] += 1
    if any(p[2] is not None for p in s[7]): priced[ops[s[2]]] += 1
for op, n in total.most_common(25): print("OP", op, n, "priced", priced[op])
gyor = [c for c in cs if 47.65 < (c.get("lat") or 0) < 47.71 and 17.58 < (c.get("lng") or 0) < 17.70]
print("GYOR", len(gyor))
for c in gyor[:3]:
    print("SAMPLE", json.dumps(c, ensure_ascii=False)[:2500])
