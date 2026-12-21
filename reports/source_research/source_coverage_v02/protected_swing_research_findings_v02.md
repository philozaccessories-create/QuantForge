# Protected Swing Research Findings v0.2

Generated UTC: 2026-12-21T05:52:34.928962+00:00

## Sources reviewed

### Relevant Swings: Which Swing Highs and Lows Matter in Trading?
- Dropbox reference: `ns:14218907617//TTrades/TTRADES - KNOWLEDGE BASE/Relevant Swings_ Which Swing Highs and Lows Matter in Trading_ - TTrades.pdf`
- Pages reviewed: 3-8

### Using PSP to Confirm Swing Points (TTFM)
- Dropbox reference: `ns:14218907617//TTrades/TTRADES - KNOWLEDGE BASE/Using PSP to Confirm Swing Points (TTFM) - TTrades.pdf`
- Pages reviewed: 3-7

### Intracandle CISD (IC-CISD) - Improve Your Entries
- Dropbox reference: `ns:14218907617//TTrades/TTRADES - KNOWLEDGE BASE/Intracandle CISD (IC-CISD) - Improve Your Entries - TTrades.pdf`
- Pages reviewed: 2-7

## Key architectural conclusions

1. Raw pivots and relevant swings must be separate concepts.
2. Failure swings must not automatically become protected swings.
3. Valid separation has no fixed numerical threshold in the reviewed source.
4. PSP is cross-asset confirmation, not a standalone entry signal.
5. IC-CISD is a distinct wick-confirmation workflow.
6. HTF bias, POI, opposing LTF delivery, CISD and continuation must be represented as separate states.

## Implementation decision

Do not patch v0.4 directly with these concepts yet. Preserve v0.4 and build the missing components as separate, testable modules.

## Coverage limitation

This report covers three newly extracted Dropbox documents only. It does not certify completion of the 122-file review.

## Outputs

- `reports/source_research/source_coverage_v02/protected_swing_evidence_matrix_v02.csv`
- `reports/source_research/source_coverage_v02/protected_swing_gap_register_v02.csv`
- `reports/source_research/source_coverage_v02/reviewed_dropbox_sources_v02.csv`