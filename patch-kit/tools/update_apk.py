#!/usr/bin/env python3
"""End-to-end patcher for one BioShock Port APK variant."""
from __future__ import annotations
import argparse
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
KIT = HERE.parent


def run(command: list[str]) -> None:
    print("$", " ".join(command))
    subprocess.run(command, check=True)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--source-apk", required=True, type=Path, help="Original APK for this ABI/version")
    ap.add_argument("--output-apk", required=True, type=Path)
    ap.add_argument("--apktool-jar", required=True, type=Path, help="Apktool 3.0.3 JAR")
    ap.add_argument("--keystore", required=True, type=Path)
    ap.add_argument("--alias", required=True)
    ap.add_argument("--keystore-pass-env", default="APK_KEYSTORE_PASS")
    ap.add_argument("--key-pass-env", default="APK_KEY_PASS")
    ap.add_argument("--icon", type=Path, default=KIT / "assets" / "BioShockiOS.webp")
    ap.add_argument("--glossary", type=Path, default=KIT / "translation.json")
    ap.add_argument("--label", default="BioShock")
    ap.add_argument("--version-suffix", default="Port (cloud)")
    ap.add_argument("--work-dir", type=Path, help="Keep intermediate decompiled/build files here")
    args = ap.parse_args()
    for p in (args.source_apk, args.apktool_jar, args.keystore, args.icon, args.glossary):
        if not p.is_file():
            raise SystemExit(f"Arquivo não encontrado: {p}")
    for env_name in (args.keystore_pass_env, args.key_pass_env):
        if not os.environ.get(env_name):
            raise SystemExit(f"Defina {env_name} no ambiente; não coloque senhas em arquivos do projeto.")

    args.output_apk.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="bioshock-patch-") as temp:
        work = args.work_dir.resolve() if args.work_dir else Path(temp)
        work.mkdir(parents=True, exist_ok=True)
        decoded = work / "decoded"
        if decoded.exists():
            shutil.rmtree(decoded)
        run(["java", "-jar", str(args.apktool_jar), "d", "-f", str(args.source_apk.resolve()), "-o", str(decoded)])
        run([sys.executable, str(HERE / "localize_ui.py"), str(decoded), str(args.glossary.resolve())])
        run([sys.executable, str(HERE / "apply_branding.py"), str(decoded), str(args.icon.resolve()),
             "--label", args.label, "--version-suffix", args.version_suffix])
        unsigned = work / "localized-unsigned.apk"
        run(["java", "-jar", str(args.apktool_jar), "b", str(decoded), "-o", str(unsigned)])
        run([sys.executable, str(HERE / "fit_and_sign.py"), "--unsigned-apk", str(unsigned),
             "--target-size", str(args.source_apk.stat().st_size), "--output", str(args.output_apk.resolve()),
             "--keystore", str(args.keystore.resolve()), "--alias", args.alias,
             "--keystore-pass-env", args.keystore_pass_env, "--key-pass-env", args.key_pass_env])
        run([sys.executable, str(HERE / "validate_apk.py"), "--original", str(args.source_apk.resolve()),
             "--patched", str(args.output_apk.resolve()), "--label", args.label,
             "--version-suffix", args.version_suffix])
    print(f"Concluído: {args.output_apk.resolve()}")


if __name__ == "__main__":
    main()
