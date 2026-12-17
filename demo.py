import json
from router import route
d = json.load(open("data/inbox.json"))
for sid, r in route(d["pending"], d["inbox"], d["now"]).items():
    got = f"{r['kind']} {r['value']} (from {r['mail']})" if r["status"] == "ready" else ""
    print(f"{sid:15} {r['status']:8} {got}")
    for mid, why in r["rejected"]:
        print(f"{'':15} ignored {mid}: {why}")
