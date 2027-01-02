#!/usr/bin/env python3
"""Dry-run-first archive utility. Preserves history using git mv."""
import argparse,json,re,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parent
MANIFEST=ROOT/"configs"/"archive_superseded_manifest_v01.json"
def git(*args):
    return subprocess.run(["git",*args],cwd=ROOT,text=True,capture_output=True,check=False)
def main():
    p=argparse.ArgumentParser()
    p.add_argument("--apply",action="store_true",help="perform git mv; default is dry-run")
    args=p.parse_args()
    manifest=json.loads(MANIFEST.read_text(encoding="utf-8"))
    for item in manifest["moves"]:
        old=item["source"]; successor=item["successor"]
        src=ROOT/old; dst=ROOT/item.get("destination",f"archive/superseded/{old}")
        if not src.exists(): print(f"SKIP missing: {old}"); continue
        if not (ROOT/successor).exists(): print(f"SKIP successor missing: {successor}"); continue
        if dst.exists(): print(f"SKIP destination exists: {dst}"); continue
        refs=git("grep","-n","-E",re.escape(Path(old).stem),"--","*.py",f":!{old}",":!archive/**")
        if refs.returncode==0 and refs.stdout.strip():
            print(f"SKIP active Python reference: {old}\n{refs.stdout.strip()}"); continue
        if refs.returncode not in (0,1): print(f"ERROR checking {old}: {refs.stderr}"); continue
        print(("MOVE" if args.apply else "WOULD MOVE")+f": {old} -> {dst.relative_to(ROOT)}")
        if args.apply:
            dst.parent.mkdir(parents=True,exist_ok=True)
            result=git("mv",old,str(dst.relative_to(ROOT)))
            if result.returncode: raise SystemExit(result.stderr)
    if not args.apply: print("\nDry run only. Review the plan, then rerun with --apply.")
if __name__=="__main__": main()
