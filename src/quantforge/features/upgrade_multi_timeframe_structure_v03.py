from pathlib import Path
import ast

ROOT = Path.home() / "QuantForge"

source = ROOT / "src/quantforge/features/multi_timeframe_structure_engine_v02.py"
target = ROOT / "src/quantforge/features/multi_timeframe_structure_engine_v03.py"

original = source.read_text()
lines = original.splitlines(keepends=True)

tree = ast.parse(original)

functions = [
    node for node in tree.body
    if isinstance(node, ast.FunctionDef)
]

start = next(
    (node.lineno - 1 for node in functions if node.name == "discover_inputs"),
    None
)

end = next(
    (node.lineno - 1 for node in functions if node.name == "load_m1"),
    None
)

if start is None or end is None or end <= start:
    raise RuntimeError("Could not identify safe function boundaries.")

new_function = '''def discover_inputs():
    """Load the latest resolved datasets and the approved clean EURCAD dataset."""
    discovered = {}
    errors = {}

    resolved_root = ROOT / "data/canonical_resolved_v01"

    if not resolved_root.exists():
        raise RuntimeError("Resolved data directory not found.")

    runs = sorted(
        p for p in resolved_root.iterdir() if p.is_dir()
    )

    if not runs:
        raise RuntimeError("No duplicate-resolution runs found.")

    selected_run = runs[-1]

    for symbol_dir in sorted(selected_run.iterdir()):
        if not symbol_dir.is_dir():
            continue

        symbol = symbol_dir.name
        candidates = list(symbol_dir.glob("*_resolved_v01.parquet"))

        if len(candidates) != 1:
            errors[symbol] = {
                "error": "Expected exactly one resolved dataset.",
                "candidates": [p.name for p in candidates],
            }
            continue

        discovered[symbol] = candidates[0]

    eurcad = (
        ROOT / "data/canonical/EURCAD/"
        "PARQUET_EURCAD_057_20261221_041519.parquet"
    )

    if not eurcad.exists():
        errors["EURCAD"] = {"error": "Approved clean EURCAD file missing."}
    else:
        discovered["EURCAD"] = eurcad

    return discovered, [
        {"symbol": symbol, **detail}
        for symbol, detail in errors.items()
    ]


'''

updated_lines = (
    lines[:start]
    + [new_function]
    + lines[end:]
)

updated = "".join(updated_lines)

updated = updated.replace(
    "multi_timeframe_structure_v02",
    "multi_timeframe_structure_v03"
)

updated = updated.replace(
    '"multi_timeframe_structure_engine_v02"',
    '"multi_timeframe_structure_engine_v03"'
)

ast.parse(updated)

target.write_text(updated)

print("Created:", target)
print("Python syntax validation: PASSED")
print("Original v0.2 preserved.")
