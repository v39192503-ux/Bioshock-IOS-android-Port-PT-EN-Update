#!/usr/bin/env python3
"""Fail if safe launcher UI candidates remain untranslated after glossary generation."""
import argparse,json
from pathlib import Path
def main():
    ap=argparse.ArgumentParser(description=__doc__); ap.add_argument("candidate_files",nargs="+"); ap.add_argument("--inventories",nargs="*",default=[]); a=ap.parse_args()
    safe,protected=set(),set()
    for fn in a.candidate_files:
        data=json.loads(Path(fn).read_text(encoding="utf-8"))
        for key,meta in data.items():
            if isinstance(meta,dict) and meta.get("risky"): protected.add(key)
            else: safe.add(key)
    unsupported=[]
    for fn in a.inventories:
        inv=json.loads(Path(fn).read_text(encoding="utf-8"))
        if inv.get("resource_table_scan_error"):
            unsupported.append(f"{inv.get('filename',fn)}: resources.arsc: {inv['resource_table_scan_error']}")
        for item in inv.get("resource_xml_skipped",[]):
            unsupported.append(f"{inv.get('filename',fn)}: unsupported resource XML pool: {item}")
    if unsupported:
        print("FAIL: resource text pools could not be audited/translated:")
        for item in unsupported: print(" - "+item)
        return 1
    if safe:
        print(f"FAIL: {len(safe)} safe launcher strings remain untranslated:")
        for key in sorted(safe)[:80]: print(" - "+key)
        return 1
    print(f"PASS: no safe untranslated launcher candidates remain; {len(protected)} protected/logic-linked strings left untouched.")
    return 0
if __name__=="__main__": raise SystemExit(main())
