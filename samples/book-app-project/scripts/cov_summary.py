import json

SOFT_THRESHOLD = 85

with open("coverage.json") as f:
    data = json.load(f)

totals = data["totals"]
pct    = totals["percent_covered"]
stmts  = totals["num_statements"]
missed = totals["missing_lines"]
files  = data.get("files", {})

print("## Coverage report")
print("| File | Stmts | Miss | Cover |")
print("| ---- | ----: | ---: | ----: |")
for path, info in sorted(files.items()):
    name = path.replace("\\", "/").split("/")[-1]
    s = info["summary"]
    print(f"| {name} | {s['num_statements']} | {s['missing_lines']} | {s['percent_covered']:.0f}% |")
print(f"| TOTAL | {stmts} | {missed} | {pct:.1f}% |")
print()
if pct < SOFT_THRESHOLD:
    print(f"WARNING: {pct:.1f}% below advisory target {SOFT_THRESHOLD}% (advisory - merge not blocked)")
else:
    print(f"OK: {pct:.1f}% meets advisory target {SOFT_THRESHOLD}%")
