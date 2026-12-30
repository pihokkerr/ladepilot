import sys, collections
sys.path.insert(0, "pipeline")
import build
doc = build.fetch_hu(); delta = build.fetch_hu(build.HU_URL + "/delta")
print("DELTA", delta.get("full"), len(delta.get("changes") or []), collections.Counter(c.get("status") for ch in delta["changes"] for c in ch.get("connectors") or []).most_common())
ops, sites = build.build_hu(doc, delta)
priced = collections.Counter(); total = collections.Counter()
for s in sites:
    total[ops[s[2]]] += 1
    if any(p[2] is not None for p in s[7]): priced[ops[s[2]]] += 1
for op, n in total.most_common(30): print("OP", op, n, "priced", priced[op])
