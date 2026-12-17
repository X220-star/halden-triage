import json

d = json.loads(open("results/call_count.json", encoding="utf-8").read())
log = d.get("log", [])
failed = [i + 1 for i, e in enumerate(log) if not e.get("ok", True)]
ok_count = len(log) - len(failed)
print(f"Total: {d['total']} | OK: {ok_count} | Failed (ok=False): {len(failed)}")
print("Failed entry numbers:", failed)
