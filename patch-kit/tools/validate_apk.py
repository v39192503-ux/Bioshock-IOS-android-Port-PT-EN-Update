#!/usr/bin/env python3
"""Static regression checks comparing a patched APK with its original source."""
from __future__ import annotations
import argparse
from hashlib import sha256
from pathlib import Path
import re
import subprocess
from zipfile import ZipFile


def run(command: list[str]) -> str:
    if command and command[0] == "apksigner":
        bat = Path(__import__("os").environ.get("ANDROID_BUILD_TOOLS", "")) / "apksigner.bat"
        if not bat.is_file():
            raise FileNotFoundError(f"apksigner.bat not found: {bat}")
        command = ["cmd.exe", "/c", str(bat), *command[1:]]
    p = subprocess.run(command, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    if p.returncode:
        raise RuntimeError(p.stdout[-3000:])
    return p.stdout


def parse_badging(apk: Path) -> dict[str, str]:
    text = run(["aapt", "dump", "badging", str(apk)])
    result: dict[str, str] = {"raw": text}
    patterns = {
        "package": r"^package: name='([^']+)'",
        "version_code": r"^package:.*?versionCode='([^']*)'",
        "version_name": r"^package:.*?versionName='([^']*)'",
        "min_sdk": r"^sdkVersion:'([^']+)'",
        "target_sdk": r"^targetSdkVersion:'([^']+)'",
        "label": r"^application-label:'([^']*)'",
        "abi": r"^native-code: (.*)$",
    }
    for key, pattern in patterns.items():
        m = re.search(pattern, text, re.M)
        result[key] = m.group(1) if m else ""
    return result


def native_hashes(apk: Path) -> dict[str, str]:
    with ZipFile(apk) as z:
        return {name: sha256(z.read(name)).hexdigest() for name in z.namelist()
                if name.startswith("lib/") and name.endswith(".so")}


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--original", required=True, type=Path)
    ap.add_argument("--patched", required=True, type=Path)
    ap.add_argument("--label", default="BioShock")
    ap.add_argument("--version-suffix", default="Port (cloud)")
    ap.add_argument("--icon-entry", default="res/drawable-nodpi/ic_launcher.png")
    args = ap.parse_args()
    original, patched = args.original.resolve(), args.patched.resolve()
    if not original.is_file() or not patched.is_file():
        raise SystemExit("Arquivo original ou APK localizado não existe.")
    if original.stat().st_size != patched.stat().st_size:
        raise SystemExit(f"Tamanho diferente: fonte={original.stat().st_size}; final={patched.stat().st_size} bytes")
    before, after = parse_badging(original), parse_badging(patched)
    for key in ("package", "version_code", "min_sdk", "target_sdk", "abi"):
        if before[key] != after[key]:
            raise SystemExit(f"Metadado {key} mudou: {before[key]!r} -> {after[key]!r}")
    if after["label"] != args.label:
        raise SystemExit(f"Rótulo inesperado: {after['label']!r}")
    old_version = before["version_name"].strip()
    suffix = args.version_suffix.strip()
    expected_version = old_version if old_version.endswith(suffix) else f"{old_version} {suffix}".strip()
    if after["version_name"] != expected_version:
        raise SystemExit(f"versionName inesperado: {after['version_name']!r}; esperado {expected_version!r}")
    if native_hashes(original) != native_hashes(patched):
        raise SystemExit("Hashes de bibliotecas nativas diferem da fonte.")
    with ZipFile(patched) as z:
        if z.testzip() is not None:
            raise SystemExit("Erro de integridade ZIP.")
        if args.icon_entry not in z.namelist():
            raise SystemExit(f"PNG do ícone não encontrado: {args.icon_entry}")
        dex = b"".join(z.read(n) for n in z.namelist() if re.fullmatch(r"classes(?:\d+)?\.dex", n))
        if b"LocaleStrings" not in dex:
            raise SystemExit("Helper de seleção de idioma LocaleStrings não encontrado nos DEX.")
    run(["apksigner", "verify", "--verbose", str(patched)])
    run(["zipalign", "-c", "4", str(patched)])
    print("VALIDADO")
    print(f"Tamanho exato: {patched.stat().st_size} bytes")
    print(f"Pacote/código: {after['package']} / {after['version_code']}")
    print(f"Rótulo/versão: {after['label']} / {after['version_name']}")
    print(f"SDK min/target: {after['min_sdk']} / {after['target_sdk']}; ABI: {after['abi']}")
    print("Ícone PNG presente; assinatura/alinhamento válidos; bibliotecas nativas idênticas.")
    print("Nota: validação estática; não substitui teste em aparelho Android real.")


if __name__ == "__main__":
    main()
