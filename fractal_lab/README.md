# Run it
Unzip into the QuantForge repo root (it uses cisd_core.py).

    pip install pandas numpy
    python fractal_lab/test_lab.py
    python fractal_lab/ablate.py EURUSD_M5.csv --tz ny7 --cost 1.0

`--tz ny7` is for usual MT5 server time; use `--tz UTC` if your timestamps are UTC.
JPY pairs: `--pip 0.01`. Limit entry at the gap: `--entry retrace`.
Results go to `fractal_results/`.

Look-ahead fix for the old cascade engine (optional, separate):

    git apply fractal_lab/lookahead_fix.patch
