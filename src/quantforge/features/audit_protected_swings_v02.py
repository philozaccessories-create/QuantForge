import json
from pathlib import Path

report = Path(
    "~/QuantForge/reports/market_behaviour/"
    "protected_swings_v02_20261221_052427.json"
).expanduser()

with report.open() as f:
    data = json.load(f)

print("\n========== PROTECTED SWINGS V0.2 AUDIT ==========\n")

def show(obj, level=0):
    indent = " " * level
    if isinstance(obj, dict):
        for k, v in obj.items():
            if isinstance(v, (dict, list)):
                print(f"{indent}{k}:")
                show(v, level + 2)
            else:
                print(f"{indent}{k}: {v}")
    elif isinstance(obj, list):
        for item in obj:
            show(item, level + 2)
    else:
        print(f"{indent}{obj}")

show(data)

print("\n========== END AUDIT ==========")
