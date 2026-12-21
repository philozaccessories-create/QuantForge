from pathlib import Path
import json
from datetime import datetime, timezone

ROOT = Path.home() / "QuantForge"

SOURCES = [
    ("TT_FRACTAL_PLAYBOOK", "Fractal Model Playbook – Daily, Hourly, and 5-Minute Chart Alignment - TTrades.pdf", "id:D-mBjrbN8HoAAAAAAAAAbg", "extracted"),
    ("TT_PHASES_ALL", "Phases of Price – Putting it all Together - TTrades.pdf", "id:D-mBjrbN8HoAAAAAAAAAGQ", "previously_extracted"),
    ("TT_PHASE_CONSOLIDATION", "Phases of Price – Part 1: How to Identify and Trade Consolidations - TTrades.pdf", "id:D-mBjrbN8HoAAAAAAAAAbQ", "partial"),
    ("TT_PHASE_EXPANSION", "Phases of Price – Part 2: How to Identify and Trade Expansion - TTrades.pdf", "id:D-mBjrbN8HoAAAAAAAAAXA", "partial"),
    ("TT_PHASE_RETRACEMENT", "Phases of Price – Part 3: How to Identify and Trade Retracements - TTrades.pdf", "id:D-mBjrbN8HoAAAAAAAAALA", "pending_full_review"),
    ("TT_MSS_CISD", "Market Structure Shift vs Change in State of Delivery Explained - TTrades.pdf", "id:D-mBjrbN8HoAAAAAAAAAMg", "extracted"),
    ("TT_CISD", "Understanding Change in State of Delivery (CISD) - TTrades.pdf", "id:D-mBjrbN8HoAAAAAAAAASw", "pending_full_review"),
    ("TT_CISD_SWINGS", "How Change in the State of Delivery (CISD) Confirms Swing Points - TTrades.pdf", "id:D-mBjrbN8HoAAAAAAAAAVA", "pending_full_review"),
    ("TT_IC_CISD", "Intracandle CISD (IC-CISD) - Improve Your Entries - TTrades.pdf", "id:D-mBjrbN8HoAAAAAAAAANQ", "extracted"),
    ("TT_PROTECTED_SWINGS", "Protected Swings in Trading - Identify and Confirm - TTrades.pdf", "id:D-mBjrbN8HoAAAAAAAAARQ", "pending_full_review"),
    ("TT_STOP_PROTECTED", "Stop Loss Mastery – Using Protected Swings for Invalidation - TTrades.pdf", "id:D-mBjrbN8HoAAAAAAAAAPA", "extracted"),
    ("TT_STOP_BETTER", "How to Have Better Stop Losses for Trading (TTFM) - TTrades.pdf", "id:D-mBjrbN8HoAAAAAAAAAYQ", "pending_full_review"),
    ("TT_A_PLUS", "A+ Entry Checklist - TTrades Fractal Model - TTrades.pdf", "id:D-mBjrbN8HoAAAAAAAAARA", "extracted"),
    ("TT_TARGETS", "How to Set Price Targets Using the Fractal Model - TTrades.pdf", "id:D-mBjrbN8HoAAAAAAAAATg", "extracted"),
    ("TT_IRL_ERL", "Internal & External Liquidity Using the TTrades Fractal Model - TTrades.pdf", "id:D-mBjrbN8HoAAAAAAAAAFA", "extracted"),
    ("TT_POI", "The Only Points of Interest That Actually Matter For Trading - TTrades.pdf", "id:D-mBjrbN8HoAAAAAAAAAQQ", "extracted"),
    ("TT_CANDLE3", "Candle 3 Closure Guide for Traders Using The Fractal Model - TTrades.pdf", "id:D-mBjrbN8HoAAAAAAAAAUw", "extracted"),
    ("TT_CANDLE2", "How to Trade Candle 2 in the Fractal Model - TTrades.pdf", "id:D-mBjrbN8HoAAAAAAAAAIw", "pending_full_review"),
    ("TT_CANDLE2_CLOSE", "Understanding Candle 2 Closures in the Fractal Model - TTrades.pdf", "id:D-mBjrbN8HoAAAAAAAAAJA", "pending_full_review"),
    ("TT_CANDLE3_MODEL", "How to Trade Candle 3 in the Fractal Model - TTrades.pdf", "id:D-mBjrbN8HoAAAAAAAAANg", "partial"),
    ("TT_TIME_RANGE", "When To Take Entries For Trading Expansions (Time & Range) - TTrades.pdf", "id:D-mBjrbN8HoAAAAAAAAAWQ", "partial"),
    ("TT_TIME_EXIT", "Using Time Based Exits For Trading Expansions (TTFM) - TTrades.pdf", "id:D-mBjrbN8HoAAAAAAAAAYA", "extracted"),
    ("TT_SMT_EXIT", "When To Take Profit Using SMT - TTrades.pdf", "id:D-mBjrbN8HoAAAAAAAAAQw", "extracted"),
    ("TT_FIB", "Understanding Fibonacci Projections With The Fractal Model - TTrades.pdf", "id:D-mBjrbN8HoAAAAAAAAAcA", "partial_visual_review_required"),
    ("TT_STDDEV", "Standard Deviation Projections Trading Guide - TTrades.pdf", "id:D-mBjrbN8HoAAAAAAAAAQA", "previously_extracted"),
    ("TT_STDDEV_AMD", "Standard Deviation Projections With AMD - TTrades.pdf", "id:D-mBjrbN8HoAAAAAAAAAaw", "previously_extracted"),
    ("TT_POSITION_SIZE", "Position Sizing in Trading: The Key to Consistent Profits - TTrades.pdf", "id:D-mBjrbN8HoAAAAAAAAAYw", "pending_extraction"),
    ("TT_BACKTEST", "Backtesting Simplified: A Clear Step-by-Step Approach - TTrades.pdf", "id:D-mBjrbN8HoAAAAAAAAALg", "pending_extraction"),
    ("TT_DEALING_RANGE", "Understanding Dealing Ranges in Trading (Get Better Risk Reward) - TTrades.pdf", "id:D-mBjrbN8HoAAAAAAAAAcQ", "pending_extraction"),
    ("TT_TIMEFRAME_ALIGNMENT", "Time Frame Alignment - TTrades.pdf", "id:D-mBjrbN8HoAAAAAAAAAeQ", "partial"),
    ("TT_TOP_DOWN", "Top-Down Analysis in Trading - TTrades.pdf", "id:D-mBjrbN8HoAAAAAAAAAIA", "extracted"),
    ("TT_HRLR_LRLR", "High Resistance vs Low Resistance Liquidity in Trading - TTrades.pdf", "id:D-mBjrbN8HoAAAAAAAAAVw", "partial"),
    ("TT_BREAKER_CONT", "Trading Breaker Blocks for Continuations - TTrades.pdf", "id:D-mBjrbN8HoAAAAAAAAAgA", "partial"),
    ("TT_BREAKER", "Breaker Blocks Simplified - TTrades.pdf", "id:D-mBjrbN8HoAAAAAAAAAWg", "partial"),
    ("TT_ORDERBLOCK_CONT", "Using Order Blocks for Continuations - TTrades.pdf", "id:D-mBjrbN8HoAAAAAAAAAZg", "pending_extraction"),
    ("TT_FVG", "Understanding Fair Value Gaps - TTrades.pdf", "id:D-mBjrbN8HoAAAAAAAAATA", "pending_extraction"),
    ("TT_IFVG", "Inversion Fair Value Gaps Explained (IFVG) - TTrades.pdf", "id:D-mBjrbN8HoAAAAAAAAAVQ", "pending_extraction"),
    ("TT_LIQUIDITY", "Understanding Liquidity: Buy Side, Sell Side, and Swing Points - TTrades.pdf", "id:D-mBjrbN8HoAAAAAAAAAJQ", "pending_extraction"),
    ("TT_DAILY_BIAS", "Easy Daily Bias Using a Mechanical Trading Framework - TTrades.pdf", "id:D-mBjrbN8HoAAAAAAAAAJg", "pending_extraction"),
    ("TT_DAILY_INVALIDATION", "Trading the Invalidation of Daily Bias - TTrades.pdf", "id:D-mBjrbN8HoAAAAAAAAAMA", "pending_extraction"),
    ("TT_ADR", "How to Use Average Daily Range (ADR) with PDH / PDL - TTrades.pdf", "id:D-mBjrbN8HoAAAAAAAAASg", "pending_extraction"),
    ("TT_POSITIONAL_ENTRY", "Positional Entries - Enter Before The Expansion - TTrades.pdf", "id:D-mBjrbN8HoAAAAAAAAAaA", "pending_extraction"),
    ("TT_RELATIVE_STRENGTH", "Relative Strength & Weakness + SMT Divergence (Full Guide) - TTrades.pdf", "id:D-mBjrbN8HoAAAAAAAAAcw", "pending_extraction"),
    ("TT_FRACTAL_INDICATOR", "TTrades Fractal Model Indicator - Full Guide - TTrades.pdf", "id:D-mBjrbN8HoAAAAAAAAAPQ", "not_extracted_size_over_5MiB"),
    ("TT_TSPOT", "Understanding20T-spot20TTrades20PDF.pdf", "id:D-mBjrbN8HoAAAAAAAAAZA", "not_extracted_size_over_5MiB"),
]

SOURCE_MAP = {s[0]: s for s in SOURCES}

def rule(rule_id, name, category, description, source_ids,
         status="source_explicit", implementation="not_implemented",
         caveat=None):
    missing = [s for s in source_ids if s not in SOURCE_MAP]
    if missing:
        raise ValueError(f"{rule_id}: unknown sources {missing}")
    return {
        "rule_id": rule_id,
        "name": name,
        "category": category,
        "description": description,
        "sources": source_ids,
        "evidence_status": status,
        "implementation_status": implementation,
        "caveat": caveat,
    }

RULES = [
    rule("PHASE-001", "Price phase cycle", "market_behaviour",
         "Represent consolidation, expansion, retracement and reversal as distinct market behaviours and transitions. Preserve the source-defined sequences; do not force every move into a single trend label.",
         ["TT_PHASES_ALL", "TT_PHASE_CONSOLIDATION", "TT_PHASE_EXPANSION", "TT_PHASE_RETRACEMENT"]),

    rule("BIAS-001", "Daily closure bias", "directional_bias",
         "A close beyond the previous day's high or low supports continuation in that direction. A sweep that fails to close beyond the prior boundary can support a reversal interpretation.",
         ["TT_FRACTAL_PLAYBOOK", "TT_TOP_DOWN"],
         caveat="The exact treatment of borderline closes and session boundaries needs formal specification."),

    rule("FRACTAL-001", "Top-down timeframe alignment", "timeframe_context",
         "Higher timeframe establishes direction; intermediate timeframe confirms structure and CISD; lower timeframe refines execution. Require alignment rather than treating a lower-timeframe signal in isolation.",
         ["TT_FRACTAL_PLAYBOOK", "TT_TOP_DOWN", "TT_TIMEFRAME_ALIGNMENT"]),

    rule("SWING-001", "Candle numbering", "swing_structure",
         "Represent Candle 1 as preceding the swing, Candle 2 as the swing candle, and Candle 3 as the following candle. Swing direction and closure type must be recorded separately.",
         ["TT_FRACTAL_PLAYBOOK", "TT_CANDLE3"]),

    rule("CLOSE-001", "Candle 2 reversal closure", "confirmation",
         "A candle sweeps the previous candle's high or low and closes back inside the previous candle's range. This is a potential reversal closure, not an automatic trade entry.",
         ["TT_FRACTAL_PLAYBOOK", "TT_CANDLE3"],
         caveat="The full Candle 2 guide still needs extraction and reconciliation."),

    rule("CLOSE-002", "Candle 3 closure", "confirmation",
         "When Candle 2 does not provide the required reversal closure, Candle 3 may confirm when it closes beyond the body of Candle 2 in the intended direction. The source also describes an equilibrium-based Candle 4 reaction.",
         ["TT_CANDLE3"],
         caveat="Do not infer a Candle 3 signal from body overlap alone; retain the source's sweep and context conditions."),

    rule("CISD-001", "Change in State of Delivery", "confirmation",
         "CISD is based on price displacing and closing through the opening price of the opposing series of candles. Store the exact candle sequence and confirmation close.",
         ["TT_MSS_CISD", "TT_IC_CISD"],
         caveat="CISD is distinct from MSS. CISD may appear earlier; MSS requires a structural swing break and close."),

    rule("SWING-002", "Protected swing confirmation", "risk_structure",
         "A protected swing forms when price reaches an important level and then closes through the candle sequence that created the move into that level. The resulting swing becomes a structural invalidation reference.",
         ["TT_STOP_PROTECTED", "TT_IC_CISD"],
         caveat="Exact buffer and order placement beyond the swing remain configurable and source-dependent."),

    rule("POI-001", "Point-of-interest search priority", "setup_context",
         "From the protected swing toward the current range, search first for a Fair Value Gap, then a relevant swing high/low, then a CISD retest. A POI identifies where to watch; it does not itself authorize entry.",
         ["TT_POI"],
         caveat="This priority is specific to the referenced TTrades framework; do not generalize it to unrelated strategies."),

    rule("ENTRY-001", "A+ Fractal entry checklist", "entry",
         "Require higher-timeframe Candle 2 closure, ideally at a POI; lower-timeframe CISD, ideally with displacement or a V-shape; a new protected swing/continuation in Candle 3; then enter with the stop at that protected swing.",
         ["TT_A_PLUS", "TT_FRACTAL_PLAYBOOK"],
         caveat="The checklist is a specific setup variant, not a universal entry rule for every model."),

    rule("STOP-001", "Protected-swing stop", "risk",
         "For bullish trades, the protected low is the structural invalidation reference; for bearish trades, the protected high is the reference. A stop must represent invalidation, not an arbitrary distance.",
         ["TT_STOP_PROTECTED", "TT_A_PLUS"]),

    rule("STOP-002", "Body-based stop alternative", "risk",
         "The source allows a swing candle body as an alternative to the wick in some circumstances, acknowledging the increased chance of being stopped before structural invalidation.",
         ["TT_STOP_PROTECTED"],
         status="source_explicit_with_tradeoff",
         caveat="Do not implement as an automatic stop-tightening rule. The separate 50-percent opposing-run rule needs its own full source review."),

    rule("TARGET-001", "Higher-timeframe liquidity targets", "targets",
         "Bullish trades look toward relevant higher-timeframe highs; bearish trades look toward relevant higher-timeframe lows. Already-cleared levels should not remain active targets.",
         ["TT_TARGETS", "TT_IRL_ERL"]),

    rule("TARGET-002", "Internal and external liquidity", "targets",
         "Treat Fair Value Gaps as internal liquidity and swing highs/lows as external liquidity. A reaction and valid closure at internal liquidity can frame a move toward external liquidity.",
         ["TT_IRL_ERL"]),

    rule("TARGET-003", "Multiple target management", "trade_management",
         "The Fractal Model supports short-term targets for partial profit-taking and higher-timeframe targets for runners.",
         ["TT_TARGETS"]),

    rule("TARGET-004", "Fibonacci projection method", "projections",
         "Use the source-defined manipulation leg and Candle 2 change in state of delivery as the projection anchor. Keep Fibonacci projection levels separate from standard-deviation projections.",
         ["TT_FIB"],
         status="source_explicit_but_incomplete",
         caveat="Exact custom Fibonacci levels require visual inspection of the PDF page; do not invent or substitute levels."),

    rule("TARGET-005", "Standard-deviation projection method", "projections",
         "Maintain a separate standard-deviation projection method using its own manipulation-leg anchors and source-defined projection zones.",
         ["TT_STDDEV", "TT_STDDEV_AMD"],
         caveat="Preserve the source's -2/-2.5 reaction area and -4 expansion reference; verify exact anchor definitions during implementation."),

    rule("EXIT-001", "A+ checklist fixed-R variant", "trade_management",
         "The A+ checklist describes a simple -1R loss / +2R win management variant, with 2R ideally reached before or in line with the higher-timeframe target.",
         ["TT_A_PLUS"],
         caveat="This is one explicit model variant, not a universal exit rule."),

    rule("EXIT-002", "Time-based expansion exit", "trade_management",
         "When an expansion is developing, the higher-timeframe candle close can be used as a potential exit instead of automatically closing at a fixed 2R. Candle behaviour must still be monitored for reversal.",
         ["TT_TIME_EXIT"],
         caveat="The exit is conditional; it is not an instruction to hold every trade until candle close."),

    rule("EXIT-003", "SMT profit-taking", "trade_management",
         "When the correlated, stronger asset reaches its target before the traded, weaker asset, that event can be used as an exit-timing signal to protect unrealised profit.",
         ["TT_SMT_EXIT"],
         caveat="Requires a defined and validated correlated-instrument mapping."),

    rule("ENTRY-002", "Expansion entry time and range filter", "entry_filter",
         "Before entering an expansion, assess how much time remains in the higher-timeframe candle and how much of its range has already been consumed. Prefer entries near the higher-timeframe open after the wick has formed.",
         ["TT_TIME_RANGE", "TT_IC_CISD"],
         status="source_explicit_but_partial"),

    rule("RISK-001", "Position sizing", "risk",
         "Position sizing must be based on the selected risk amount and the actual structural stop distance, with instrument-specific contract and tick-value calculations.",
         ["TT_POSITION_SIZE"],
         status="pending_source_extraction",
         caveat="Do not implement numerical sizing assumptions until the position-sizing source has been extracted and checked."),

    rule("TEST-001", "Source-model backtesting", "validation",
         "Backtests must evaluate the defined source model, preserve the entry/stop/target/exit logic, and distinguish in-sample from out-of-sample evidence.",
         ["TT_BACKTEST"],
         status="pending_source_extraction",
         caveat="Backtesting methodology document still needs extraction. Realistic spread, commission and slippage remain mandatory QuantForge engineering requirements."),
]

def main():
    configs = ROOT / "configs"
    docs = ROOT / "docs"
    reports = ROOT / "reports" / "source_research"
    for p in (configs, docs, reports):
        p.mkdir(parents=True, exist_ok=True)

    now = datetime.now(timezone.utc).isoformat()

    source_records = [
        {
            "source_key": key,
            "title": title,
            "dropbox_id": dropbox_id,
            "review_status": status,
            "authority": "primary_source_guide",
        }
        for key, title, dropbox_id, status in SOURCES
    ]

    source_payload = {
        "registry_version": "0.1",
        "created_utc": now,
        "source_folder": "/TTrades/TTRADES - KNOWLEDGE BASE",
        "folder_entries_discovered": 111,
        "sources": source_records,
        "limitations": [
            "The source folder listing contains 111 entries; this registry currently indexes the core documents selected for the first implementation pass.",
            "The 27 MB Fractal Model Indicator guide exceeds the Dropbox text extraction limit and requires an alternate review route.",
            "The 6 MB T-spot PDF exceeds the Dropbox text extraction limit and requires an alternate review route.",
            "Some extraction output was truncated and additional fetches encountered a rate limit.",
            "A source marked partial or pending has not been treated as fully reviewed.",
        ],
    }

    rules_payload = {
        "registry_version": "0.1",
        "created_utc": now,
        "principle": "Source documents guide implementation; empirical evidence may challenge them, but changes must be explicit, versioned and traceable.",
        "rules": RULES,
    }

    (configs / "source_registry_v01.json").write_text(
        json.dumps(source_payload, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    (configs / "source_rules_v01.json").write_text(
        json.dumps(rules_payload, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )

    lines = [
        "# QuantForge Source Model Specification v0.1",
        "",
        f"Created UTC: {now}",
        "",
        "## Governing principle",
        "",
        "The source documents are the primary guides for model behaviour. QuantForge may challenge a source rule with evidence, but must not silently replace it. Every rule must retain its source, status, implementation version and validation evidence.",
        "",
        "## Rule register",
        "",
    ]
    for r in RULES:
        lines += [
            f"### {r['rule_id']} — {r['name']}",
            "",
            f"**Category:** {r['category']}",
            "",
            r["description"],
            "",
            f"**Evidence status:** `{r['evidence_status']}`",
            "",
            f"**Implementation status:** `{r['implementation_status']}`",
            "",
            "**Sources:** " + ", ".join(r["sources"]),
            "",
        ]
        if r["caveat"]:
            lines += [f"**Caveat:** {r['caveat']}", ""]
    lines += [
        "## Important policy distinctions",
        "",
        "- The fixed 2R checklist, time-based exits, liquidity targets, Fibonacci projections and standard-deviation projections are separate policies.",
        "- Fibonacci and standard-deviation projection methods must never be merged into one formula.",
        "- A point of interest is not an entry signal; confirmation is a separate event.",
        "- A protected swing is a structural invalidation reference, not a generic fixed-distance stop.",
        "- Future information such as next-state labels or forward outcomes must never enter live model features.",
        "",
        "## Research still required",
        "",
        "- Complete the remaining source-document extractions.",
        "- Inspect image-based Fibonacci levels and other diagram-only rules.",
        "- Extract position sizing and backtesting methodology.",
        "- Reconcile any contradictory rules without silently choosing one.",
        "- Add page/section-level citations to every rule before production implementation.",
        "",
    ]
    (docs / "source_model_spec_v01.md").write_text(
        "\n".join(lines), encoding="utf-8"
    )

    # Basic integrity checks
    source_keys = {s["source_key"] for s in source_records}
    broken = [
        r["rule_id"] for r in RULES
        if not set(r["sources"]).issubset(source_keys)
    ]
    assert not broken, f"Rules with missing sources: {broken}"
    assert len({r["rule_id"] for r in RULES}) == len(RULES)

    report = {
        "created_utc": now,
        "source_count": len(source_records),
        "rule_count": len(RULES),
        "rules_with_sources": sum(bool(r["sources"]) for r in RULES),
        "unresolved_source_rules": [
            r["rule_id"] for r in RULES
            if r["evidence_status"].startswith("pending")
            or "incomplete" in r["evidence_status"]
            or "partial" in r["evidence_status"]
        ],
        "outputs": [
            str(configs / "source_registry_v01.json"),
            str(configs / "source_rules_v01.json"),
            str(docs / "source_model_spec_v01.md"),
        ],
    }
    (reports / "source_registry_build_v01.json").write_text(
        json.dumps(report, indent=2) + "\n", encoding="utf-8"
    )

    print("\nQUANTFORGE SOURCE REGISTRY v0.1")
    print("--------------------------------")
    print(f"Source documents indexed: {len(source_records)}")
    print(f"Source-backed rules created: {len(RULES)}")
    print(f"Rules with source references: {report['rules_with_sources']}")
    print("\nCreated:")
    for path in report["outputs"]:
        print(f"  {path}")
    print(f"\nBuild report: {reports / 'source_registry_build_v01.json'}")
    print("\nNo market data or existing engine files were modified.")

if __name__ == "__main__":
    main()
