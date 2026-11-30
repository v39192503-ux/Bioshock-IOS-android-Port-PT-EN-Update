#!/usr/bin/env python3
"""Align/sign an APK and (when it fits) match the original source byte size.

The residual bytes are inert: zero-filled data in a reserved assets entry and, for
up to 65,535 bytes, that entry's ZIP comment. Never remove app/game content to fit.
"""
from __future__ import annotations
import argparse
from copy import copy
import os
from pathlib import Path
import subprocess
import tempfile
import zipfile

MAX_COMMENT = 65_535
BASE_PAD_NAME = "assets/.size-preservation.bin"


def run(command: list[str]) -> None:
    if command and command[0] == "apksigner":
        bat = Path(os.environ.get("ANDROID_BUILD_TOOLS", "")) / "apksigner.bat"
        if not bat.is_file():
            raise FileNotFoundError(f"apksigner.bat not found: {bat}")
        command = ["cmd.exe", "/c", str(bat), *command[1:]]
    result = subprocess.run(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    if result.returncode:
        raise RuntimeError(f"Falha ({result.returncode}) em {command[0]}: {result.stderr[-2000:]}")


def choose_pad_name(apk: Path) -> str:
    with zipfile.ZipFile(apk) as z:
        names = set(z.namelist())
    name = BASE_PAD_NAME
    i = 1
    while name in names:
        name = f"assets/.size-preservation-{i}.bin"
        i += 1
    return name


def write_unsigned(source: Path, destination: Path, pad_name: str, pad_size: int, comment_size: int) -> None:
    with zipfile.ZipFile(source, "r") as zin, zipfile.ZipFile(destination, "w", allowZip64=True) as zout:
        zout.comment = zin.comment
        for info in zin.infolist():
            new_info = copy(info)
            new_info.header_offset = 0
            zout.writestr(new_info, zin.read(info.filename), compress_type=info.compress_type, compresslevel=9)
        if pad_size or comment_size:
            pad = zipfile.ZipInfo(pad_name, date_time=(2026, 1, 1, 0, 0, 0))
            pad.compress_type = zipfile.ZIP_STORED
            pad.create_system = 3
            pad.external_attr = 0o100644 << 16
            pad.comment = bytes(comment_size)
            zout.writestr(pad, bytes(pad_size), compress_type=zipfile.ZIP_STORED)


def make_signed(unsigned_source: Path, output: Path, work: Path, pad_name: str, pad_size: int,
                comment_size: int, keystore: Path, alias: str, ks_env: str, key_env: str) -> int:
    unsigned = work / "candidate-unsigned.apk"
    aligned = work / "candidate-aligned.apk"
    write_unsigned(unsigned_source, unsigned, pad_name, pad_size, comment_size)
    run(["zipalign", "-f", "4", str(unsigned), str(aligned)])
    output.parent.mkdir(parents=True, exist_ok=True)
    output.unlink(missing_ok=True)
    run(["apksigner", "sign", "--v4-signing-enabled", "false", "--ks", str(keystore),
         "--ks-key-alias", alias, "--ks-pass", f"env:{ks_env}", "--key-pass", f"env:{key_env}",
         "--out", str(output), str(aligned)])
    return output.stat().st_size


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--unsigned-apk", required=True, type=Path)
    ap.add_argument("--target-size", required=True, type=int, help="Original APK size in bytes")
    ap.add_argument("--output", required=True, type=Path)
    ap.add_argument("--keystore", required=True, type=Path)
    ap.add_argument("--alias", required=True)
    ap.add_argument("--keystore-pass-env", default="APK_KEYSTORE_PASS")
    ap.add_argument("--key-pass-env", default="APK_KEY_PASS")
    args = ap.parse_args()
    for name in (args.keystore_pass_env, args.key_pass_env):
        if not os.environ.get(name):
            raise SystemExit(f"Defina a variável de ambiente {name}; a senha não deve ser gravada no código.")
    if not args.unsigned_apk.is_file() or not args.keystore.is_file():
        raise SystemExit("APK sem assinatura ou keystore não encontrado.")
    if args.target_size <= 0:
        raise SystemExit("--target-size precisa ser o tamanho original positivo em bytes.")

    pad_name = choose_pad_name(args.unsigned_apk)
    with tempfile.TemporaryDirectory(prefix="bioshock-sign-") as temp:
        work = Path(temp)
        baseline = make_signed(args.unsigned_apk, args.output, work, pad_name, 0, 0,
                               args.keystore, args.alias, args.keystore_pass_env, args.key_pass_env)
        if baseline > args.target_size:
            args.output.unlink(missing_ok=True)
            raise SystemExit(f"O APK assinado sem padding já excede a fonte: {baseline} > {args.target_size}. Reduza recursos não funcionais; não remova conteúdo do jogo.")
        pad_size = args.target_size - baseline
        comment_size = 0
        seen: set[tuple[int, int]] = set()
        for attempt in range(1, 41):
            state = (pad_size, comment_size)
            if state in seen:
                pad_size = max(0, pad_size - 1024)
                comment_size = 0
            seen.add(state)
            actual = make_signed(args.unsigned_apk, args.output, work, pad_name, pad_size, 0,
                                 args.keystore, args.alias, args.keystore_pass_env, args.key_pass_env)
            delta = args.target_size - actual
            if delta == 0:
                comment_size = 0
                break
            if 0 < delta <= MAX_COMMENT:
                actual = make_signed(args.unsigned_apk, args.output, work, pad_name, pad_size, delta,
                                     args.keystore, args.alias, args.keystore_pass_env, args.key_pass_env)
                if actual == args.target_size:
                    comment_size = delta
                    break
                delta = args.target_size - actual
            if delta > MAX_COMMENT:
                pad_size += delta - MAX_COMMENT // 2
            elif delta < 0:
                pad_size = max(0, pad_size + delta - 4096)
                if pad_size == 0 and baseline > args.target_size:
                    raise SystemExit("Não é possível reduzir ao tamanho-alvo sem remover dados funcionais.")
            print(f"tentativa {attempt}: padding={pad_size}, diferença={delta}, tamanho={actual}/{args.target_size}")
        else:
            args.output.unlink(missing_ok=True)
            raise SystemExit("Não foi possível chegar ao tamanho exato; o arquivo final não deve ser distribuído.")

    actual_size = args.output.stat().st_size
    if actual_size != args.target_size:
        args.output.unlink(missing_ok=True)
        raise SystemExit(f"Falha de tamanho: {actual_size} != {args.target_size}")
    try:
        run(["apksigner", "verify", "--verbose", str(args.output)])
        run(["zipalign", "-c", "4", str(args.output)])
        with zipfile.ZipFile(args.output) as z:
            if z.testzip() is not None:
                raise RuntimeError("O ZIP do APK contém erro de integridade.")
            if pad_name in z.namelist():
                info = z.getinfo(pad_name)
                if info.file_size != pad_size or len(info.comment) != comment_size:
                    raise RuntimeError("O padding final não corresponde ao ajuste validado.")
    except Exception:
        args.output.unlink(missing_ok=True)
        raise
    print(f"OK: {args.output} ({args.target_size} bytes), assinatura e alinhamento verificados.")


if __name__ == "__main__":
    main()
