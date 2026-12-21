from pathlib import Path
import re

ROOT = Path.home() / "QuantForge/src/quantforge/features"

SOURCE = ROOT / "protected_swing_engine_v03.py"
TARGET = ROOT / "protected_swing_engine_v04.py"

code = SOURCE.read_text()


def replace_function(source, function_name, replacement):
    pattern = rf"(?ms)^def {function_name}\(.*?(?=^def |\Z)"
    updated, count = re.subn(
        pattern,
        replacement.rstrip() + "\n\n",
        source,
        count=1
    )
    if count != 1:
        raise RuntimeError(f"Could not safely replace {function_name}")
    return updated


# ---------------------------------------------------------
# 1. MORE STRICT HTF CANDLE 2 / CANDLE 3 DETECTION
# ---------------------------------------------------------

new_closures = r'''
def detect_htf_closures(htf):
    """
    Source-guided HTF closure detection.

    C2:
      Sweep the previous candle's extreme and close inside
      the previous candle's full range.

    C3:
      The immediately preceding candle swept an extreme but
      failed to close back inside the previous candle's range.
      The current candle must then close beyond the full range
      of that failed C2 candle.

    C3 is an explicit mechanical interpretation. It still
    requires visual validation against the original guides.
    """

    htf = htf.copy()

    ph = htf["high"].shift(1)
    pl = htf["low"].shift(1)

    # Candle 2
    htf["c2_bullish"] = (
        (htf["low"] < pl) &
        (htf["close"] > pl) &
        (htf["close"] < ph)
    )

    htf["c2_bearish"] = (
        (htf["high"] > ph) &
        (htf["close"] < ph) &
        (htf["close"] > pl)
    )

    # Did the previous candle sweep but fail its C2 closure?
    previous_swept_low = (
        htf["low"].shift(1) < htf["low"].shift(2)
    )
    previous_swept_high = (
        htf["high"].shift(1) > htf["high"].shift(2)
    )

    previous_bull_c2_failed = (
        previous_swept_low &
        ~(
            (htf["close"].shift(1) > htf["low"].shift(2)) &
            (htf["close"].shift(1) < htf["high"].shift(2))
        )
    )

    previous_bear_c2_failed = (
        previous_swept_high &
        ~(
            (htf["close"].shift(1) < htf["high"].shift(2)) &
            (htf["close"].shift(1) > htf["low"].shift(2))
        )
    )

    # Candle 3 must close beyond the entire failed C2 candle.
    htf["c3_bullish"] = (
        previous_bull_c2_failed &
        (htf["close"] > htf["high"].shift(1)) &
        (htf["close"] > htf["open"].shift(1))
    )

    htf["c3_bearish"] = (
        previous_bear_c2_failed &
        (htf["close"] < htf["low"].shift(1)) &
        (htf["close"] < htf["open"].shift(1))
    )

    htf["closure_bullish"] = (
        htf["c2_bullish"] | htf["c3_bullish"]
    )

    htf["closure_bearish"] = (
        htf["c2_bearish"] | htf["c3_bearish"]
    )

    htf["closure_type_bullish"] = np.select(
        [htf["c2_bullish"], htf["c3_bullish"]],
        ["C2", "C3"],
        default=None
    )

    htf["closure_type_bearish"] = np.select(
        [htf["c2_bearish"], htf["c3_bearish"]],
        ["C2", "C3"],
        default=None
    )

    return htf
'''

code = replace_function(
    code,
    "detect_htf_closures",
    new_closures
)


# ---------------------------------------------------------
# 2. POI MUST BE TOUCHED BEFORE THE LTF CISD
# ---------------------------------------------------------

new_cisd = r'''
def find_ltf_cisd(df, hour_start, hour_close, direction, poi=None):
    """
    Find an LTF CISD inside the HTF candle.

    v0.4 correction:
      - A previously formed POI must be supplied.
      - Price must touch that POI first.
      - CISD must occur on a later LTF candle.
      - A CISD on the same candle as the first POI touch is
        rejected because OHLC data cannot establish intrabar
        event ordering.
      - Sequence extraction uses positional rows, not assumed
        continuous minute timestamps.
    """

    if poi is None:
        return None

    window = df.loc[
        (df.index >= hour_start) &
        (df.index < hour_close)
    ]

    if window.empty:
        return None

    poi_low = float(poi["low"])
    poi_high = float(poi["high"])

    # Find first LTF candle that actually touches the POI.
    touches = (
        (window["low"] <= poi_high) &
        (window["high"] >= poi_low)
    )

    touch_positions = [
        i for i, touched in enumerate(touches.to_numpy())
        if touched
    ]

    if not touch_positions:
        return None

    first_touch_pos = touch_positions[0]
    first_touch_time = window.index[first_touch_pos]

    if direction == "bullish":
        event_mask = (
            window["bullish_cisd"].fillna(False).astype(bool)
        )
        length_col = "bullish_cisd_sequence_length"
        extreme_col = "low"
        reducer = np.min
    else:
        event_mask = (
            window["bearish_cisd"].fillna(False).astype(bool)
        )
        length_col = "bearish_cisd_sequence_length"
        extreme_col = "high"
        reducer = np.max

    event_positions = [
        i for i, flag in enumerate(event_mask.to_numpy())
        if flag and i > first_touch_pos
    ]

    for event_pos in event_positions:

        event_time = window.index[event_pos]
        event = window.iloc[event_pos]

        length = int(event[length_col])

        if length <= 0:
            continue

        # Use the actual preceding rows.
        sequence_start_pos = event_pos - length

        if sequence_start_pos < 0:
            continue

        sequence = window.iloc[
            sequence_start_pos:event_pos
        ]

        if len(sequence) != length:
            continue

        level = float(
            reducer(sequence[extreme_col].to_numpy(float))
        )

        return {
            "event_time": event_time,
            "sequence_start": sequence.index[0],
            "sequence_length": length,
            "level": level,
            "poi_touch_time": first_touch_time
        }

    return None
'''

code = replace_function(
    code,
    "find_ltf_cisd",
    new_cisd
)


# ---------------------------------------------------------
# 3. UPDATE THE CALL TO PASS THE SELECTED POI
# ---------------------------------------------------------

call_pattern = (
    r"cisd\s*=\s*find_ltf_cisd\(\s*"
    r"df\s*,\s*hour_start\s*,\s*hour_close\s*,\s*direction\s*"
    r"\)"
)

code, call_count = re.subn(
    call_pattern,
    """cisd = find_ltf_cisd(
                df,
                hour_start,
                hour_close,
                direction,
                poi=poi
            )""",
    code,
    count=1
)

if call_count != 1:
    raise RuntimeError(
        "Could not safely update find_ltf_cisd call. "
        "Original v0.3 remains untouched."
    )


# ---------------------------------------------------------
# 4. MAKE INVALIDATION LIMITATION EXPLICIT
# ---------------------------------------------------------

code = code.replace(
    '"Structural level breached"',
    '"Price breached protected level; trend-continuation context not assessed"'
)

# Add POI touch time to the event record.
needle = '"ltf_cisd_event_utc": cisd["event_time"],'

if needle in code:
    code = code.replace(
        needle,
        needle + '\n                "poi_touch_time_utc": cisd["poi_touch_time"],',
        1
    )
else:
    raise RuntimeError(
        "Could not locate event timestamp field. "
        "Original v0.3 remains untouched."
    )


# ---------------------------------------------------------
# 5. CHANGE VERSIONED OUTPUT NAMES
# ---------------------------------------------------------

code = code.replace(
    "protected_swings_v03",
    "protected_swings_v04"
)

code = code.replace(
    "_protected_swings_v03.parquet",
    "_protected_swings_v04.parquet"
)

# Write new file only.
TARGET.write_text(code)

print("PROTECTED SWING ENGINE v0.4 CREATED")
print(TARGET)
print()
print("v0.3 was not modified.")
print("v0.3 outputs were not modified.")
print()
print("Corrections applied:")
print("1. More restrictive C3 mechanical interpretation.")
print("2. POI touch must precede LTF CISD.")
print("3. Same-candle POI/CISD events are rejected.")
print("4. Sequence uses actual preceding rows.")
print("5. Invalidation limitation is explicitly recorded.")
print("6. POI touch timestamp is stored.")
