#!/usr/bin/env python3
"""Prepare an auditable work folder for a future BioShock Port APK update."""
from __future__ import annotations
import argparse
import hashlib
import json
import os
from pathlib import Path
import sys
import zipfile
import struct

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
from bioshock_patcher import axml, apkio, dexio, translate  # noqa: E402


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def prepare(apk: Path, outdir: Path) -> None:
    outdir.mkdir(parents=True, exist_ok=True)
    cfg = translate.load_config(str(HERE / "data" / "config.json"))
    table, _ = translate.load_translations(cfg)
    with zipfile.ZipFile(apk) as z:
        manifest = axml.manifest_info(z.read("AndroidManifest.xml"))
        dex_names = sorted(n for n in z.namelist() if n.endswith(".dex"))
        dex_info = {}
        blobs = []
        for name in dex_names:
            raw = z.read(name)
            d = dexio.Dex(raw)
            blobs.append(raw)
            dex_info[name] = {
                "sha256": sha256_bytes(raw),
                "strings": d.ssz,
                "classes": d.csz,
                "methods": d.msz,
                "types": d.tsz,
                "sections": sorted(hex(x) for x in d.secs),
            }
        libs = {
            name: {"size": len(z.read(name)), "sha256": sha256_bytes(z.read(name))}
            for name in sorted(z.namelist())
            if name.startswith("lib/") and name.endswith(".so")
        }
        extra_strings = []
        resource_table_scan_error = None
        try:
            resource_blob = z.read("resources.arsc")
            resource_pool = struct.unpack_from('<HHIIIIII', resource_blob, 12)
            if resource_pool[0] != 1 or resource_pool[4] != 0:
                raise ValueError("unsupported or styled resources.arsc string pool")
            extra_strings.extend((value, "resources.arsc") for value in axml.read_pool(resource_blob, 12))
        except Exception as exc:
            resource_table_scan_error = str(exc)
        skipped_resource_xml = []
        for resource_name in sorted(n for n in z.namelist() if n.startswith("res/") and n.endswith(".xml")):
            try:
                xml_blob = z.read(resource_name)
                pool = struct.unpack_from('<HHIIIIII', xml_blob, 8)
                if pool[0] != 1 or pool[4] != 0:
                    skipped_resource_xml.append(resource_name)
                    continue
                extra_strings.extend((value, resource_name) for value in axml.read_pool(xml_blob, 8))
            except Exception:
                skipped_resource_xml.append(resource_name)
                continue
        candidates = translate.untranslated_candidates(blobs, table, cfg, extra_strings=extra_strings)
        report = {
            "source": str(apk.resolve()),
            "filename": apk.name,
            "size": apk.stat().st_size,
            "sha256": sha256_bytes(apk.read_bytes()),
            "manifest": manifest,
            "signer_sha256": apkio.read_v2_cert_sha256(apk.read_bytes()),
            "native_libraries": libs,
            "dex": dex_info,
            "translation_keys_loaded": len(table),
            "untranslated_candidates": len(candidates),
            "resource_xml_skipped": skipped_resource_xml,
            "resource_table_scan_error": resource_table_scan_error,
        }
    stem = apk.stem
    (outdir / f"{stem}.inventory.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    (outdir / f"{stem}.untranslated.json").write_text(
        json.dumps(candidates, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(f"OK: {apk.name}: {len(candidates)} candidatos; inventário em {outdir}")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("apk", nargs="+", type=Path)
    ap.add_argument("--outdir", type=Path, default=Path("future-update-audit"))
    args = ap.parse_args()
    for apk in args.apk:
        if not apk.is_file():
            raise SystemExit(f"APK não encontrado: {apk}")
        prepare(apk, args.outdir)


if __name__ == "__main__":
    main()
