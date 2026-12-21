from pathlib import Path

source = Path.home() / "QuantForge/src/quantforge/features/protected_swing_engine_v03.py"
output = Path.home() / "QuantForge/reports/market_behaviour/protected_swing_v03_logic_inspection.txt"

code = source.read_text()

sections = [
    ("HTF CLOSURE DETECTION", "def detect_htf_closures", "def build_prior_htf_pois"),
    ("POI DETECTION", "def build_prior_htf_pois", "def find_ltf_cisd"),
    ("LTF CISD DETECTION", "def find_ltf_cisd", "def process_file"),
]

with output.open("w") as f:
    for title, start, end in sections:
        a = code.find(start)
        b = code.find(end, a + 1)

        f.write(f"\n{'='*70}\n{title}\n{'='*70}\n")

        if a == -1 or b == -1:
            f.write("SECTION NOT FOUND\n")
        else:
            f.write(code[a:b])

    f.write("\n\n" + "="*70 + "\nINVALIDATION LOGIC\n" + "="*70 + "\n")
    a = code.find("if not event_df.empty:")
    b = code.find('symbol = path.name.split', a)

    if a != -1 and b != -1:
        f.write(code[a:b])
    else:
        f.write("SECTION NOT FOUND\n")

print("INSPECTION FILE CREATED:")
print(output)
print("\nOpen it with:")
print(f"open '{output}'")
