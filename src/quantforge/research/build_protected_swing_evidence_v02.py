from pathlib import Path
import csv
import json
from datetime import datetime, timezone

ROOT = Path.home() / "QuantForge"
OUT = ROOT / "reports/source_research/source_coverage_v02"
OUT.mkdir(parents=True, exist_ok=True)

SOURCES = [
    {
        "id": "DROPBOX_RELEVANT_SWINGS",
        "name": "Relevant Swings: Which Swing Highs and Lows Matter in Trading?",
        "path": "ns:14218907617//TTrades/TTRADES - KNOWLEDGE BASE/Relevant Swings_ Which Swing Highs and Lows Matter in Trading_ - TTrades.pdf",
        "pages": "3-8"
    },
    {
        "id": "DROPBOX_PSP",
        "name": "Using PSP to Confirm Swing Points (TTFM)",
        "path": "ns:14218907617//TTrades/TTRADES - KNOWLEDGE BASE/Using PSP to Confirm Swing Points (TTFM) - TTrades.pdf",
        "pages": "3-7"
    },
    {
        "id": "DROPBOX_IC_CISD",
        "name": "Intracandle CISD (IC-CISD) - Improve Your Entries",
        "path": "ns:14218907617//TTrades/TTRADES - KNOWLEDGE BASE/Intracandle CISD (IC-CISD) - Improve Your Entries - TTrades.pdf",
        "pages": "2-7"
    }
]

EVIDENCE = [
    {
        "topic": "Swing definition",
        "rule": "A bullish swing has a low with higher lows on both sides; a bearish swing has a high with lower highs on both sides.",
        "source": "DROPBOX_RELEVANT_SWINGS",
        "pages": "3",
        "type": "SOURCE_RULE",
        "component": "Relevant Swing Engine",
        "implementation": "Add source-specific swing definition alongside existing primitive pivot detection.",
        "status": "REQUIRES_IMPLEMENTATION"
    },
    {
        "topic": "Failure swing filtering",
        "rule": "A swing too close to prior highs or lows, without meaningful range separation, may be a failure swing rather than a relevant swing.",
        "source": "DROPBOX_RELEVANT_SWINGS",
        "pages": "3-4",
        "type": "SOURCE_RULE",
        "component": "Relevant Swing Engine",
        "implementation": "Distinguish raw pivots from relevant swings. Do not treat every confirmed pivot as a protected structural level.",
        "status": "REQUIRES_IMPLEMENTATION"
    },
    {
        "topic": "Valid separation",
        "rule": "Clear range expansion between swings creates separation. The source explicitly gives no strict numerical formula.",
        "source": "DROPBOX_RELEVANT_SWINGS",
        "pages": "4",
        "type": "SOURCE_RULE",
        "component": "Relevant Swing Engine",
        "implementation": "Preserve separation as a measurable but configurable research feature. Do not invent a fixed ATR threshold.",
        "status": "REQUIRES_RESEARCH"
    },
    {
        "topic": "Relevant swing lookback",
        "rule": "Use the current higher timeframe and look back three higher-timeframe candles, including the current one.",
        "source": "DROPBOX_RELEVANT_SWINGS",
        "pages": "7-8",
        "type": "SOURCE_RULE",
        "component": "Relevant Swing Engine",
        "implementation": "Implement a rolling three-HTF-candle relevance window. In live operation, distinguish incomplete current candles from closed candles.",
        "status": "REQUIRES_IMPLEMENTATION"
    },
    {
        "topic": "Swing relevance changes",
        "rule": "When a relevant high or low fails to produce a reversal, the next extreme may become the new relevant level.",
        "source": "DROPBOX_RELEVANT_SWINGS",
        "pages": "8",
        "type": "SOURCE_RULE",
        "component": "Relevant Swing Lifecycle",
        "implementation": "Track changing relevance separately from permanent historical pivot records.",
        "status": "REQUIRES_IMPLEMENTATION"
    },
    {
        "topic": "PSP definition",
        "rule": "A PSP is a difference in candle closing direction between correlated assets with otherwise corresponding structure.",
        "source": "DROPBOX_PSP",
        "pages": "3",
        "type": "SOURCE_RULE",
        "component": "PSP Confirmation Engine",
        "implementation": "Create a separate cross-asset feature. Preserve asset pair, timeframe and candle alignment.",
        "status": "REQUIRES_IMPLEMENTATION"
    },
    {
        "topic": "PSP dependency",
        "rule": "PSP is meaningful only after a valid higher-timeframe fractal model exists.",
        "source": "DROPBOX_PSP",
        "pages": "3-4",
        "type": "SOURCE_RULE",
        "component": "PSP Confirmation Engine",
        "implementation": "Require a valid model-state input before PSP can qualify as confirmation.",
        "status": "REQUIRES_IMPLEMENTATION"
    },
    {
        "topic": "PSP is not an entry",
        "rule": "PSP confirms an existing model; it must not independently create a setup.",
        "source": "DROPBOX_PSP",
        "pages": "5-7",
        "type": "SOURCE_RULE",
        "component": "Setup Qualification",
        "implementation": "Prevent PSP from independently generating entry signals.",
        "status": "ARCHITECTURE_REQUIREMENT"
    },
    {
        "topic": "PSP and protected swings",
        "rule": "After a valid fractal model and PSP, wait for intracandle CISD to create a protected swing.",
        "source": "DROPBOX_PSP",
        "pages": "5-6",
        "type": "SOURCE_RULE",
        "component": "Protected Swing Engine",
        "implementation": "Connect PSP confirmation to IC-CISD workflow without merging their definitions.",
        "status": "REQUIRES_IMPLEMENTATION"
    },
    {
        "topic": "IC-CISD definition",
        "rule": "Price reaches a POI, takes liquidity to form a new high or low, then closes back through the candles that formed that extreme.",
        "source": "DROPBOX_IC_CISD",
        "pages": "3",
        "type": "SOURCE_RULE",
        "component": "Intracandle CISD Engine",
        "implementation": "Test the complete liquidity-taking and close-back-through sequence.",
        "status": "REQUIRES_VERIFICATION"
    },
    {
        "topic": "IC-CISD timing",
        "rule": "An opposing lower-timeframe move forms the HTF wick; CISD against that move confirms the wick before continuation.",
        "source": "DROPBOX_IC_CISD",
        "pages": "3-4",
        "type": "SOURCE_RULE",
        "component": "Intracandle CISD Engine",
        "implementation": "Track HTF candle open, opposing LTF delivery, CISD confirmation and subsequent continuation separately.",
        "status": "REQUIRES_IMPLEMENTATION"
    },
    {
        "topic": "IC-CISD workflow",
        "rule": "Establish HTF bias, identify a POI, wait for price to reach it, allow an opposing LTF trend to form, then require CISD and continuation.",
        "source": "DROPBOX_IC_CISD",
        "pages": "5-6",
        "type": "SOURCE_RULE",
        "component": "Intracandle CISD Engine",
        "implementation": "Require directional context and POI interaction before accepting an IC-CISD event.",
        "status": "REQUIRES_IMPLEMENTATION"
    },
    {
        "topic": "Late IC-CISD",
        "rule": "A late shift in the HTF candle may leave insufficient room for expansion; waiting for the next candle may be preferable.",
        "source": "DROPBOX_IC_CISD",
        "pages": "6",
        "type": "SOURCE_RULE",
        "component": "Entry Timing",
        "implementation": "Record the fraction of HTF candle elapsed at confirmation. Do not invent a cutoff before testing.",
        "status": "REQUIRES_RESEARCH"
    }
]

GAPS = [
    {
        "gap_id": "GAP_001",
        "topic": "Relevant versus raw swings",
        "current_v04": "Uses structural events but does not implement the three-HTF-candle relevance filter.",
        "required": "Separate raw pivot, relevant swing, failure swing and protected swing states.",
        "priority": "HIGH"
    },
    {
        "gap_id": "GAP_002",
        "topic": "Valid separation",
        "current_v04": "No source-defined separation assessment.",
        "required": "Measure swing separation while preserving the source's lack of a fixed numerical threshold.",
        "priority": "HIGH"
    },
    {
        "gap_id": "GAP_003",
        "topic": "PSP",
        "current_v04": "No correlated-asset candle-close comparison.",
        "required": "Separate PSP feature and confirmation workflow.",
        "priority": "MEDIUM"
    },
    {
        "gap_id": "GAP_004",
        "topic": "Intracandle CISD",
        "current_v04": "Detects LTF CISD inside an HTF candle but does not fully model opposing wick formation and subsequent continuation.",
        "required": "Build a dedicated IC-CISD state machine.",
        "priority": "HIGH"
    },
    {
        "gap_id": "GAP_005",
        "topic": "HTF bias and POI",
        "current_v04": "POI touch and CISD ordering are checked, but the complete valid fractal workflow is not enforced.",
        "required": "Connect bias, POI, opposing LTF delivery, CISD and continuation.",
        "priority": "HIGH"
    },
    {
        "gap_id": "GAP_006",
        "topic": "Candle timing",
        "current_v04": "No source-based early-versus-late IC-CISD assessment.",
        "required": "Record confirmation position within the HTF candle and validate timing empirically.",
        "priority": "MEDIUM"
    }
]

def write_csv(filename, rows):
    path = OUT / filename
    fields = list(rows[0].keys())
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)
    return path

evidence_file = write_csv(
    "protected_swing_evidence_matrix_v02.csv", EVIDENCE
)

gap_file = write_csv(
    "protected_swing_gap_register_v02.csv", GAPS
)

source_file = write_csv(
    "reviewed_dropbox_sources_v02.csv", SOURCES
)

report = [
    "# Protected Swing Research Findings v0.2",
    "",
    f"Generated UTC: {datetime.now(timezone.utc).isoformat()}",
    "",
    "## Sources reviewed",
    "",
]

for source in SOURCES:
    report += [
        f"### {source['name']}",
        f"- Dropbox reference: `{source['path']}`",
        f"- Pages reviewed: {source['pages']}",
        ""
    ]

report += [
    "## Key architectural conclusions",
    "",
    "1. Raw pivots and relevant swings must be separate concepts.",
    "2. Failure swings must not automatically become protected swings.",
    "3. Valid separation has no fixed numerical threshold in the reviewed source.",
    "4. PSP is cross-asset confirmation, not a standalone entry signal.",
    "5. IC-CISD is a distinct wick-confirmation workflow.",
    "6. HTF bias, POI, opposing LTF delivery, CISD and continuation must be represented as separate states.",
    "",
    "## Implementation decision",
    "",
    "Do not patch v0.4 directly with these concepts yet. Preserve v0.4 and build the missing components as separate, testable modules.",
    "",
    "## Coverage limitation",
    "",
    "This report covers three newly extracted Dropbox documents only. It does not certify completion of the 122-file review.",
    "",
    "## Outputs",
    "",
    f"- `{evidence_file}`",
    f"- `{gap_file}`",
    f"- `{source_file}`"
]

report_file = OUT / "protected_swing_research_findings_v02.md"
report_file.write_text("\n".join(report), encoding="utf-8")

summary = {
    "version": "0.2",
    "sources_reviewed_in_this_build": len(SOURCES),
    "evidence_records": len(EVIDENCE),
    "identified_gaps": len(GAPS),
    "full_dropbox_review_complete": False,
    "v04_modified": False,
    "outputs": [
        str(evidence_file),
        str(gap_file),
        str(source_file),
        str(report_file)
    ]
}

summary_file = OUT / "protected_swing_research_summary_v02.json"
summary_file.write_text(json.dumps(summary, indent=2), encoding="utf-8")

print("\nPROTECTED SWING EVIDENCE MATRIX v0.2")
print("=" * 48)
print("Sources reviewed:", len(SOURCES))
print("Evidence records:", len(EVIDENCE))
print("Implementation gaps:", len(GAPS))
print("\nCreated:")
for path in summary["outputs"]:
    print(path)
print(summary_file)
print("\nExisting engines and Dropbox files were not modified.")
