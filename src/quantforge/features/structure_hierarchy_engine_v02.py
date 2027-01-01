"""Deprecated v0.2 batch interface backed by canonical v0.3 hierarchy.

The v0.2 module remains as a compatibility entry point for existing jobs.
All swing definitions are delegated to swing_hierarchy_engine_v03.
"""
from pathlib import Path
from datetime import datetime, timezone
import json
import pandas as pd
from .swing_hierarchy_engine_v03 import hierarchy_frame

ROOT = Path.home() / "QuantForge"
INPUT_ROOT = ROOT / "data/features/structure_primitives_v01"
OUTPUT_ROOT = ROOT / "data/features/structure_hierarchy_v03"
REPORT_ROOT = ROOT / "reports/market_behaviour"
VERSION = "canonical_swing_hierarchy_v03"
SOURCE = "Canonical recursive ST -> IT -> LT hierarchy; one shared implementation"

def process_file(path, output_dir):
    df=pd.read_parquet(path)
    if "timestamp_utc" not in df.columns:
        raise ValueError("timestamp_utc column missing")
    result=hierarchy_frame(df)
    result["hierarchy_version"]=VERSION
    result["hierarchy_source"]=SOURCE
    output_dir.mkdir(parents=True,exist_ok=True)
    symbol=str(df["symbol"].iloc[0]) if "symbol" in df.columns and len(df) else path.stem.split("_")[0]
    destination=output_dir/f"{symbol}_structure_hierarchy_v03.parquet"
    result.to_parquet(destination,index=False)
    counts={}
    for tier in ("st","it","lt"):
        for polarity in ("high","low"):
            col=f"{tier}_{polarity}_confirmed"
            counts[f"{tier}_{polarity}s"]=int(result[col].sum())
    return {"symbol":symbol,"input_file":str(path),"output_file":str(destination),"rows":len(result),"counts":counts}

def main():
    run_id=datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    output_dir=OUTPUT_ROOT/run_id
    REPORT_ROOT.mkdir(parents=True,exist_ok=True)
    files=sorted(INPUT_ROOT.rglob("*_structure_v01.parquet"))
    if not files: raise FileNotFoundError(f"No structure primitive Parquet files found in {INPUT_ROOT}")
    results=[]; errors=[]
    for path in files:
        try:
            r=process_file(path,output_dir); results.append(r); print(r)
        except Exception as exc:
            errors.append({"file":str(path),"error":str(exc)})
            print(f"FAILED: {path.name}: {exc}")
    report={"version":VERSION,"run_id":run_id,"source":SOURCE,"results":results,"errors":errors,
            "method":"BASE pivots -> ST -> IT -> LT; each tier uses immediate same-polarity neighbours.",
            "availability":"Every promoted event is timestamped only when its right constituent is confirmed.",
            "limitations":["Strict one-bar local pivots remain the base candidate definition.","This is structural classification, not a trade signal."]}
    report_path=REPORT_ROOT/f"structure_hierarchy_v03_{run_id}.json"
    report_path.write_text(json.dumps(report,indent=2,default=str))
    print(f"Completed: {len(results)}; failed: {len(errors)}; report: {report_path}")

if __name__=="__main__":
    main()
