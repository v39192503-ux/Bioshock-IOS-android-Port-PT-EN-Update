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
        candidates = translate.untranslated_candidates(blobs, table, cfg)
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
