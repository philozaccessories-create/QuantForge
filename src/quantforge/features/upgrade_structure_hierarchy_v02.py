from pathlib import Path

ROOT = Path.home() / "QuantForge"

source = ROOT / "src/quantforge/features/structure_hierarchy_engine_v01.py"
target = ROOT / "src/quantforge/features/structure_hierarchy_engine_v02.py"

s = source.read_text()

start = s.index("def classify_intermediate_term(")
end = s.index("\ndef initialise_columns(", start)

replacement = '''def classify_intermediate_term(short_events, direction, output):
    """
    Intermediate-term low: centre short-term low is lower than
    both neighbouring short-term lows.

    Intermediate-term high: centre short-term high is higher than
    both neighbouring short-term highs.

    Availability is delayed until the right-hand structure confirms.
    """
    results = []

    for i in range(1, len(short_events) - 1):
        left = short_events[i - 1]
        centre = short_events[i]
        right = short_events[i + 1]

        if direction == "low":
            valid = (
                centre["price"] < left["price"]
                and centre["price"] < right["price"]
            )
            prefix = "intermediate_term_low"
        else:
            valid = (
                centre["price"] > left["price"]
                and centre["price"] > right["price"]
            )
            prefix = "intermediate_term_high"

        if not valid:
            continue

        event = {
            **centre,
            "available_pos": right["available_pos"],
            "available_time": right["available_time"],
            "left_neighbour_price": left["price"],
            "right_neighbour_price": right["price"],
        }

        mark_event(output, event["available_pos"], prefix, event)
        results.append(event)

    return results

'''

s = s[:start] + replacement + s[end:]

s = s.replace("structure_hierarchy_v01", "structure_hierarchy_v02")
s = s.replace("Structure Hierarchy Engine v0.1", "Structure Hierarchy Engine v0.2")
s = s.replace("STRUCTURE HIERARCHY ENGINE v0.1", "STRUCTURE HIERARCHY ENGINE v0.2")

target.write_text(s)

print("Created:", target)
