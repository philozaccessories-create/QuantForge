from pathlib import Path
import csv
import json
from datetime import datetime, timezone

ROOT = Path.home() / "QuantForge"
OUT = ROOT / "reports/source_research/source_coverage_v02"
OUT.mkdir(parents=True, exist_ok=True)

def read_csv(name):
    path = OUT / name
    with path.open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))

def write_csv(name, rows):
    path = OUT / name
    if not rows:
        return path
    fields = list(dict.fromkeys(k for row in rows for k in row))
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)
    return path

evidence = read_csv("protected_swing_evidence_matrix_v02.csv")
gaps = read_csv("protected_swing_gap_register_v02.csv")
sources = read_csv("reviewed_dropbox_sources_v02.csv")

new_sources = [
    {
        "id": "DROPBOX_IDEAL_FORMATION",
        "name": "TTrades Ideal Formation - High Probability Swing Points",
        "pages": "3-8",
        "path": "ns:14218907617//TTrades/TTRADES - KNOWLEDGE BASE/TTrades Ideal Formation - High Probability Swing Points - TTrades.pdf"
    },
    {
        "id": "DROPBOX_STOP_LOSSES",
        "name": "How to Have Better Stop Losses for Trading (TTFM)",
        "pages": "2-9",
        "path": "ns:14218907617//TTrades/TTRADES - KNOWLEDGE BASE/How to Have Better Stop Losses for Trading (TTFM) - TTrades.pdf"
    },
    {
        "id": "DROPBOX_CISD_GENERAL",
        "name": "Understanding Change in State of Delivery (CISD)",
        "pages": "2-5",
        "path": "ns:14218907617//TTrades/TTRADES - KNOWLEDGE BASE/Understanding Change in State of Delivery (CISD) - TTrades.pdf"
    },
    {
        "id": "DROPBOX_CANDLE_4",
        "name": "TTrades Fractal Model - Candle 4",
        "pages": "2-13",
        "path": "ns:14218907617//TTrades/TTRADES - KNOWLEDGE BASE/TTrades Fractal Model - Candle 4 - TTrades.pdf"
    }
]

new_evidence = [
    {
        "topic": "Ideal Formation definition",
        "rule": "An Ideal Formation occurs when a Candle 2 or Candle 3 closure simultaneously creates a protected swing.",
        "source": "DROPBOX_IDEAL_FORMATION",
        "pages": "3",
        "type": "SOURCE_RULE",
        "component": "Protected Swing Qualification",
        "implementation": "Separate ordinary candle closure from ideal formation qualification.",
        "status": "REQUIRES_IMPLEMENTATION"
    },
    {
        "topic": "Protected swing formation",
        "rule": "A protected swing is created when price closes through the series of opposing candles that led into the high or low.",
        "source": "DROPBOX_IDEAL_FORMATION",
        "pages": "3-4",
        "type": "SOURCE_RULE",
        "component": "Protected Swing Engine",
        "implementation": "Record the exact opposing candle series and the first candle's opening price.",
        "status": "REQUIRES_VERIFICATION"
    },
    {
        "topic": "Ideal bullish formation",
        "rule": "Price sweeps liquidity beneath a low, Candle 2 or Candle 3 closes bullish through the opposing down-close candle series, establishing a protected low.",
        "source": "DROPBOX_IDEAL_FORMATION",
        "pages": "3-5",
        "type": "SOURCE_RULE",
        "component": "Protected Swing Engine",
        "implementation": "Require sweep, directional closure and opposing-series break for this formation route.",
        "status": "REQUIRES_IMPLEMENTATION"
    },
    {
        "topic": "Ideal bearish formation",
        "rule": "Price sweeps liquidity above a high, Candle 2 or Candle 3 closes bearish through the opposing up-close candle series, establishing a protected high.",
        "source": "DROPBOX_IDEAL_FORMATION",
        "pages": "3-5",
        "type": "SOURCE_RULE",
        "component": "Protected Swing Engine",
        "implementation": "Implement the bearish mirror of the bullish route.",
        "status": "REQUIRES_IMPLEMENTATION"
    },
    {
        "topic": "Candle 2 versus Ideal Formation",
        "rule": "A Candle 2 closure is not ideal if it fails to close through the opposing candle series, even if it closes beyond Candle 1's body.",
        "source": "DROPBOX_IDEAL_FORMATION",
        "pages": "5",
        "type": "SOURCE_RULE",
        "component": "Candle Closure Qualification",
        "implementation": "Maintain separate candle_closure_valid and ideal_formation_valid fields.",
        "status": "ARCHITECTURE_REQUIREMENT"
    },
    {
        "topic": "Candle 3 completion",
        "rule": "Candle 2 may establish directional intent while Candle 3 completes the protected swing by closing through the opposing candle series.",
        "source": "DROPBOX_IDEAL_FORMATION",
        "pages": "6",
        "type": "SOURCE_RULE",
        "component": "Candle Closure Qualification",
        "implementation": "Track formation state across candles rather than requiring every confirmation on Candle 2.",
        "status": "REQUIRES_IMPLEMENTATION"
    },
    {
        "topic": "Ideal Formation and Candle 4",
        "rule": "When the protected swing forms on Candle 3, Candle 4 is treated as the continuation candle.",
        "source": "DROPBOX_IDEAL_FORMATION",
        "pages": "6-7",
        "type": "SOURCE_RULE",
        "component": "Continuation Engine",
        "implementation": "Connect completed swing formation to a separate continuation state.",
        "status": "REQUIRES_IMPLEMENTATION"
    },
    {
        "topic": "Ideal Formation POI",
        "rule": "An Ideal Formation should occur at a meaningful POI such as an FVG, liquidity sweep, previous high or low, premium or discount array, or HTF POI.",
        "source": "DROPBOX_IDEAL_FORMATION",
        "pages": "7-8",
        "type": "SOURCE_RULE",
        "component": "POI Qualification",
        "implementation": "Do not qualify an ideal formation solely from candle geometry.",
        "status": "REQUIRES_IMPLEMENTATION"
    },
    {
        "topic": "Default stop placement",
        "rule": "The general stop is placed at the swing point of the continuation or protected swing.",
        "source": "DROPBOX_STOP_LOSSES",
        "pages": "2-4",
        "type": "SOURCE_RULE",
        "component": "Structural Risk Engine",
        "implementation": "Use the protected swing point as the default structural invalidation level.",
        "status": "REQUIRES_IMPLEMENTATION"
    },
    {
        "topic": "Opposing run measurement",
        "rule": "For bullish continuation, measure from the swing low being traded away from to the swing high that formed that low. Reverse for bearish continuation.",
        "source": "DROPBOX_STOP_LOSSES",
        "pages": "4",
        "type": "SOURCE_RULE",
        "component": "Structural Risk Engine",
        "implementation": "Build opposing-run endpoints from confirmed structural relationships.",
        "status": "REQUIRES_IMPLEMENTATION"
    },
    {
        "topic": "50 percent stop refinement",
        "rule": "A candle-body stop is valid as a refinement when the relevant opposing candle body is beyond the 50 percent level of the opposing run.",
        "source": "DROPBOX_STOP_LOSSES",
        "pages": "5-7",
        "type": "SOURCE_RULE",
        "component": "Structural Risk Engine",
        "implementation": "Calculate opposing-run equilibrium and test the body location before allowing refined stops.",
        "status": "REQUIRES_IMPLEMENTATION"
    },
    {
        "topic": "Invalid body-stop refinement",
        "rule": "If the candle body does not extend beyond the opposing-run midpoint, retain the swing-point stop or seek a more refined entry.",
        "source": "DROPBOX_STOP_LOSSES",
        "pages": "6-8",
        "type": "SOURCE_RULE",
        "component": "Structural Risk Engine",
        "implementation": "Reject unjustified stop tightening. Do not move stops merely to force a target R multiple.",
        "status": "ARCHITECTURE_REQUIREMENT"
    },
    {
        "topic": "CISD sequence definition",
        "rule": "Bullish-to-bearish CISD occurs when a series of up-close candles is followed by a close below the opening price of the first candle. The reverse applies for bearish-to-bullish.",
        "source": "DROPBOX_CISD_GENERAL",
        "pages": "3-4",
        "type": "SOURCE_RULE",
        "component": "CISD Engine",
        "implementation": "Preserve sequence start, direction, first candle open and confirmation close.",
        "status": "SOURCE_REINFORCEMENT"
    },
    {
        "topic": "CISD and liquidity",
        "rule": "The source associates CISD with a likely liquidity sweep and rejection of previous delivery.",
        "source": "DROPBOX_CISD_GENERAL",
        "pages": "3-5",
        "type": "SOURCE_RULE",
        "component": "CISD Context",
        "implementation": "Keep liquidity context as a separate qualification field; do not assume every raw CISD is a protected swing.",
        "status": "REQUIRES_IMPLEMENTATION"
    },
    {
        "topic": "Candle 4 directional expectation",
        "rule": "After a confirmed swing low and strong bullish Candle 3 close, Candle 4 is expected to expand from the upper half of Candle 3. Reverse for bearish setups.",
        "source": "DROPBOX_CANDLE_4",
        "pages": "3-4",
        "type": "SOURCE_RULE",
        "component": "Continuation Engine",
        "implementation": "Record Candle 3 equilibrium and Candle 4 directional behaviour separately.",
        "status": "REQUIRES_IMPLEMENTATION"
    },
    {
        "topic": "Candle 4 timeframe workflow",
        "rule": "Start with daily bias, use an hourly or 30-minute structural timeframe, then refine entries on a lower timeframe.",
        "source": "DROPBOX_CANDLE_4",
        "pages": "4-5",
        "type": "SOURCE_RULE",
        "component": "Timeframe Alignment",
        "implementation": "Make timeframe roles configurable; don't hardcode one instrument-specific hierarchy.",
        "status": "SOURCE_REINFORCEMENT"
    },
    {
        "topic": "Candle 4 POI and CISD",
        "rule": "After retracement into a middle-timeframe FVG or low/high, use lower-timeframe CISD to confirm the wick and intended continuation.",
        "source": "DROPBOX_CANDLE_4",
        "pages": "6-10",
        "type": "SOURCE_RULE",
        "component": "Continuation Entry",
        "implementation": "Require POI interaction and lower-timeframe confirmation before continuation qualification.",
        "status": "REQUIRES_IMPLEMENTATION"
    },
    {
        "topic": "Candle 3 equilibrium",
        "rule": "Candle 3 equilibrium is used to frame Candle 4 bias; deep retracements are inconsistent with the described expansion model.",
        "source": "DROPBOX_CANDLE_4",
        "pages": "4-5",
        "type": "SOURCE_RULE",
        "component": "Continuation Engine",
        "implementation": "Store Candle 3 high, low and 50 percent equilibrium as separate reference levels.",
        "status": "REQUIRES_IMPLEMENTATION"
    }
]

existing_keys = {
    (r["topic"], r["source"])
    for r in evidence
}

for row in new_evidence:
    key = (row["topic"], row["source"])
    if key not in existing_keys:
        evidence.append(row)
        existing_keys.add(key)

for row in new_sources:
    if row["id"] not in {s["id"] for s in sources}:
        sources.append({
            "id": row["id"],
            "name": row["name"],
            "pages": row["pages"],
            "path": row["path"]
        })

new_gaps = [
    {
        "gap_id": "GAP_007",
        "topic": "Ideal Formation",
        "current_v04": "C2/C3 closure and protected swing qualification are not represented as separate states.",
        "required": "Require closure plus opposing-series break for Ideal Formation.",
        "priority": "HIGH"
    },
    {
        "gap_id": "GAP_008",
        "topic": "Candle 2 to Candle 3 lifecycle",
        "current_v04": "C3 logic is a mechanical interpretation and does not preserve all formation stages.",
        "required": "Track C2 intent, C2 failure where applicable, C3 completion and final protected swing confirmation.",
        "priority": "HIGH"
    },
    {
        "gap_id": "GAP_009",
        "topic": "Structural stop refinement",
        "current_v04": "No opposing-run midpoint validation for candle-body stops.",
        "required": "Build a separate stop refinement module using the source's 50 percent rule.",
        "priority": "HIGH"
    },
    {
        "gap_id": "GAP_010",
        "topic": "Candle 4 continuation",
        "current_v04": "No dedicated Candle 4 continuation state or Candle 3 equilibrium workflow.",
        "required": "Model continuation separately from swing confirmation.",
        "priority": "MEDIUM"
    }
]

existing_gap_ids = {g["gap_id"] for g in gaps}
for row in new_gaps:
    if row["gap_id"] not in existing_gap_ids:
        gaps.append(row)

conflicts = [
    {
        "conflict_id": "CONFLICT_001",
        "topic": "CISD definition versus protected swing qualification",
        "source_a": "Understanding Change in State of Delivery (CISD), pages 3-4",
        "source_b": "TTrades Ideal Formation, pages 3-5",
        "difference": "General CISD is a close through the first opening price of the opposing candle sequence. Ideal Formation additionally requires a liquidity sweep, a relevant POI and closure through the opposing candle series to establish a protected swing.",
        "resolution": "Treat general CISD, protected swing and Ideal Formation as distinct qualification levels. A CISD event alone must not automatically create an Ideal Formation.",
        "status": "PROVISIONAL_RECONCILIATION"
    },
    {
        "conflict_id": "CONFLICT_002",
        "topic": "Candle 2 and Candle 3 confirmation",
        "source_a": "Candle 2/Candle 3 closure guides",
        "source_b": "TTrades Ideal Formation, pages 5-7",
        "difference": "A valid candle closure may occur without immediately confirming a protected swing. Candle 3 may complete the opposing-series break after Candle 2 establishes intent.",
        "resolution": "Represent candle closure and protected-swing confirmation as separate states. Preserve the sequence across candles.",
        "status": "PROVISIONAL_RECONCILIATION"
    },
    {
        "conflict_id": "CONFLICT_003",
        "topic": "CISD versus IC-CISD",
        "source_a": "Understanding Change in State of Delivery (CISD)",
        "source_b": "Intracandle CISD (IC-CISD)",
        "difference": "General CISD describes a delivery shift. IC-CISD applies a CISD inside an HTF candle to confirm that its wick has likely formed.",
        "resolution": "Use one underlying CISD detector with distinct event context and lifecycle fields for ordinary CISD and IC-CISD.",
        "status": "PROVISIONAL_RECONCILIATION"
    }
]

write_csv("protected_swing_evidence_matrix_v03.csv", evidence)
write_csv("protected_swing_gap_register_v03.csv", gaps)
write_csv("reviewed_dropbox_sources_v03.csv", sources)
write_csv("protected_swing_conflicts_v03.csv", conflicts)

report = [
    "# Protected Swing Evidence Matrix v0.3",
    "",
    f"Generated UTC: {datetime.now(timezone.utc).isoformat()}",
    "",
    f"- Sources recorded: {len(sources)}",
    f"- Evidence records: {len(evidence)}",
    f"- Implementation gaps: {len(gaps)}",
    f"- Provisional reconciliations: {len(conflicts)}",
    "",
    "## Architectural decisions",
    "",
    "1. Raw CISD is not automatically a protected swing.",
    "2. A valid Candle 2 or Candle 3 closure is not automatically an Ideal Formation.",
    "3. Ideal Formation requires protected-swing confirmation at a meaningful POI.",
    "4. IC-CISD is a distinct context of CISD used to confirm HTF wick formation.",
    "5. PSP remains an additional cross-asset confirmation, not a standalone setup.",
    "6. Swing-point stops are the default. Body-stop refinement requires the source's opposing-run 50 percent test.",
    "7. Candle 4 continuation must be evaluated separately from the event that confirmed the swing.",
    "",
    "## Conflict handling",
    "",
    "The conflict register records provisional reconciliations, not final resolutions. More source documents may qualify or change these interpretations.",
    "",
    "## Coverage limitation",
    "",
    "Only seven documents have been reviewed in this evidence build. The complete Dropbox collection review is not finished.",
    "",
    "v0.4 remains unchanged."
]
(OUT / "protected_swing_research_findings_v03.md").write_text(
    "\n".join(report), encoding="utf-8"
)

summary = {
    "version": "0.3",
    "sources_recorded": len(sources),
    "evidence_records": len(evidence),
    "implementation_gaps": len(gaps),
    "provisional_reconciliations": len(conflicts),
    "dropbox_review_complete": False,
    "protected_swing_v04_modified": False
}
(OUT / "protected_swing_research_summary_v03.json").write_text(
    json.dumps(summary, indent=2), encoding="utf-8"
)

print("\nEVIDENCE MATRIX v0.3 COMPLETE")
print("=" * 42)
print("Sources:", len(sources))
print("Evidence records:", len(evidence))
print("Implementation gaps:", len(gaps))
print("Provisional reconciliations:", len(conflicts))
print("Output directory:", OUT)
print("v0.4 modified: NO")
