#!/usr/bin/env python3
"""Validate exactly one matching BioShock Port ARM32 + ARM64 APK pair."""
import argparse, json
from pathlib import Path
EXPECTED_ABIS = {"arm64-v8a", "armeabi-v7a"}
def main():
    ap=argparse.ArgumentParser(description=__doc__); ap.add_argument("inventories",nargs="+"); ap.add_argument("--package",default=None,help="optional required package ID; by default both APKs must share one package"); a=ap.parse_args()
    if len(a.inventories)!=2: raise SystemExit(f"ERROR: expected exactly two APK inventories; got {len(a.inventories)}")
    seen,versions,version_codes,signers={},set(),set(),set(); packages=set()
    for name in a.inventories:
        p=Path(name); d=json.loads(p.read_text(encoding="utf-8")); m=d.get("manifest") or {}
        if not m.get("package"): raise SystemExit(f"ERROR: {p.name}: package missing")
        if a.package and m.get("package")!=a.package: raise SystemExit(f"ERROR: {p.name}: unexpected package {m.get('package')!r}; expected {a.package!r}")
        packages.add(m["package"])
        if not m.get("versionName"): raise SystemExit(f"ERROR: {p.name}: versionName missing")
        libs=d.get("native_libraries") or {}; abis={x.split("/")[1] for x in libs if x.startswith("lib/") and len(x.split("/"))>2}
        if len(abis)!=1: raise SystemExit(f"ERROR: {p.name}: expected exactly one native ABI; found {sorted(abis)}")
        abi=next(iter(abis))
        if abi not in EXPECTED_ABIS: raise SystemExit(f"ERROR: {p.name}: unsupported ABI {abi!r}")
        if abi in seen: raise SystemExit(f"ERROR: duplicate ABI {abi}")
        seen[abi]=d; versions.add(m["versionName"]); version_codes.add((m.get("versionCode"),m.get("versionCodeMajor")))
        if d.get("signer_sha256"): signers.add(d["signer_sha256"])
        print(f"FOUND: {d.get('filename',p.name)} | version={m['versionName']} | ABI={abi}")
    if set(seen)!=EXPECTED_ABIS: raise SystemExit(f"ERROR: both ARM32 and ARM64 are required; found {sorted(seen)}")
    if len(packages)!=1: raise SystemExit(f"ERROR: APK package IDs differ: {sorted(packages)}")
    if len(versions)!=1: raise SystemExit(f"ERROR: APK versions differ: {sorted(versions)}")
    if len(version_codes)!=1: raise SystemExit(f"ERROR: APK versionCode values differ: {sorted(version_codes)}")
    if len(signers)>1: raise SystemExit("ERROR: original APK signer differs between architectures")
    print(f"PASS: BioShock Port {next(iter(versions))} ARM32 + ARM64 pair | package={next(iter(packages))}")
if __name__=="__main__": main()
