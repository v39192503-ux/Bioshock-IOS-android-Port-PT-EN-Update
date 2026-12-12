#!/usr/bin/env python3
"""Legacy 0.9.34 pinned-baseline validator; not used by the universal update workflow."""
import argparse, json, sys
from pathlib import Path
def main():
    p=argparse.ArgumentParser()
    p.add_argument("inventories", nargs="+")
    p.add_argument("--manifest", default="data/launcher_version.json")
    a=p.parse_args()
    manifest=json.loads(Path(a.manifest).read_text(encoding="utf-8"))
    version=manifest["launcher_version"]; package=manifest["package"]
    expected=manifest["source_apks"]; seen=set(); errors=[]
    for name in a.inventories:
        path=Path(name); data=json.loads(path.read_text(encoding="utf-8"))
        filename=data.get("filename",path.name.removesuffix(".inventory.json")+".apk")
        item=expected.get(filename)
        if item is None:
            errors.append(f"{filename}: no pinned source APK entry"); continue
        m=data.get("manifest",{})
        if m.get("versionName") != version: errors.append(f"{filename}: versionName {m.get('versionName')!r}; expected {version!r}")
        if m.get("package") != package: errors.append(f"{filename}: package {m.get('package')!r}; expected {package!r}")
        if data.get("sha256") != item["sha256"]: errors.append(f"{filename}: source SHA-256 differs from pinned {version} baseline")
        libs=data.get("native_libraries",{})
        abis={k.split("/")[1] for k in libs if k.startswith("lib/") and len(k.split("/"))>2}
        if item["abi"] not in abis: errors.append(f"{filename}: expected ABI {item['abi']}; found {sorted(abis)}")
        if item["abi"] in seen: errors.append(f"duplicate ABI inventory: {item['abi']}")
        seen.add(item["abi"])
        print(f"CHECKED: {filename}, version {version}, ABI {item['abi']}")
    expected_abis={x["abi"] for x in expected.values()}
    if seen != expected_abis: errors.append(f"expected both ABIs {sorted(expected_abis)}, found {sorted(seen)}")
    if errors:
        for e in errors: print("ERROR:",e,file=sys.stderr)
        return 1
    print(f"PASS: both source APKs match pinned BioShock launcher {version}")
    return 0
if __name__=="__main__": raise SystemExit(main())
