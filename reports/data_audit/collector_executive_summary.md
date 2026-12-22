# QUANTFORGE — COLLECTOR AUDIT
## Executive Summary
Date: 21 December 2026

### 1. CONFIRMED FINDINGS
- Mt5Collector.mqh exists in Downloads.
- Uses append-only CSV writing.
- Tracks the last collected M1 candle.
- Skips previously recorded candles.
- Targets completed candles, not the forming candle.
- Saves collection state for recovery after restarting.
- Separates tick, bar, heartbeat and symbol-specification collection.

### 2. UNRESOLVED FINDINGS
- Collector source writes monthly files under raw/bars_m1/SYMBOL/.
- Audited files are stored as m1_bars.csv.
- The relationship between these formats is unconfirmed.
- The EA calling the collector has not been identified.
- Previously reported duplicate counts require independent verification.
- Tick timestamp consistency and historical coverage remain under investigation.

### 3. CONCLUSION
The collector has duplicate-prevention mechanisms, but this does not prove the audited market data is clean.

The origin and processing history of the 19 M1 CSV files remain unverified.

Original market data must not be modified, sorted, deduplicated or merged during this investigation.

### 4. NEXT ACTIONS
1. Identify the EA calling Mt5Collector.mqh.
2. Trace the origin of the 19 m1_bars.csv files.
3. Independently verify duplicate timestamps and repeated OHLC records.
4. Check timestamp formats, timezone consistency and chronological ordering.
5. Validate OHLC integrity and missing market periods.
6. Preserve original files and record findings separately.

### 5. QUANTFORGE STATUS
- Market data inventory: Completed.
- Collector provenance: Under investigation.
- Data integrity: Not yet verified.
- Data cleaning: Not authorised.
- Data readiness: Not yet established.

### FINAL POSITION
Do not assume the data is faulty or reliable.

Establish provenance, independently validate integrity, then approve the dataset for QuantForge.
