#!/usr/bin/env python3
"""Patch BioShock Port launcher/port strings to pt-BR while retaining English elsewhere.

Only selected launcher/port Smali classes are edited. Game assets, native libraries,
and the internal graphics tokens fit/stretch/zoom/off are not translated.
"""
from __future__ import annotations
import argparse
import json
import re
from pathlib import Path

TARGET_CLASSES = ("LauncherActivity", "BioShockActivity", "QuickMenu")
PROTECTED_TOKENS = {"fit", "stretch", "zoom", "off"}
CONST_RE = re.compile(
    r'^(?P<indent>[ \t]*)const-string(?:/jumbo)?[ \t]+'
    r'(?P<reg>v\d+),[ \t]*"(?P<literal>(?:\\.|[^"\\])*)"(?P<tail>[ \t]*(?:#.*)?)$'
)


def unescape_smali(value: str) -> str:
    out: list[str] = []
    i = 0
    escapes = {"n": "\n", "r": "\r", "t": "\t", "b": "\b", "f": "\f", "\\": "\\", "'": "'", '"': '"'}
    while i < len(value):
        if value[i] != "\\" or i + 1 >= len(value):
            out.append(value[i]); i += 1; continue
        c = value[i + 1]
        if c == "u" and i + 5 < len(value):
            try:
                out.append(chr(int(value[i + 2:i + 6], 16)))
                i += 6
                continue
            except ValueError:
                pass
        out.append(escapes.get(c, c))
        i += 2
    return "".join(out)


def escape_smali(value: str) -> str:
    return (value.replace("\\", "\\\\").replace('"', '\\"')
            .replace("\n", "\\n").replace("\r", "\\r")
            .replace("\t", "\\t").replace("\b", "\\b").replace("\f", "\\f"))


def find_targets(root: Path) -> list[Path]:
    found: list[Path] = []
    for name in TARGET_CLASSES:
        matches = sorted(p for smali_root in root.glob("smali*") if smali_root.is_dir()
                         for p in smali_root.rglob(f"{name}.smali"))
        if matches:
            found.append(matches[0])
        else:
            print(f"AVISO: classe {name}.smali não encontrada; confira o APK antes de continuar.")
    if not found:
        raise SystemExit("Nenhuma classe-alvo encontrada. Decodifique o APK e confira o package path.")
    return found


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("decoded_dir", type=Path)
    ap.add_argument("glossary", type=Path)
    args = ap.parse_args()
    root = args.decoded_dir.resolve()
    glossary = json.loads(args.glossary.read_text(encoding="utf-8"))
    lookup = {unescape_smali(k): unescape_smali(v) for k, v in glossary.items()}
    files = find_targets(root)
    used: dict[str, str] = {}
    protected_seen: set[str] = set()
    already_patched = 0

    for path in files:
        lines = path.read_text(encoding="utf-8").splitlines()
        output: list[str] = []
        changed = False
        for i, line in enumerate(lines):
            match = CONST_RE.match(line)
            output.append(line)
            if not match:
                continue
            key = unescape_smali(match.group("literal"))
            if key in PROTECTED_TOKENS:
                protected_seen.add(key)
                continue
            if key not in lookup:
                continue
            used[key] = lookup[key]
            following = "\n".join(lines[i + 1:i + 4])
            if "LocaleStrings;->t(Ljava/lang/String;)Ljava/lang/String;" in following:
                already_patched += 1
                continue
            indent, reg = match.group("indent"), match.group("reg")
            output.extend([
                indent + f"invoke-static/range {{{reg} .. {reg}}}, Lcom/bioshockport/LocaleStrings;->t(Ljava/lang/String;)Ljava/lang/String;",
                indent + f"move-result-object {reg}",
            ])
            changed = True
        if changed:
            path.write_text("\n".join(output) + "\n", encoding="utf-8")

    if not used:
        raise SystemExit("Nenhuma string do glossário foi encontrada nas classes-alvo; interrompido.")

    helper = files[0].parent / "LocaleStrings.smali"
    helper_lines = [
        ".class public final Lcom/bioshockport/LocaleStrings;",
        ".super Ljava/lang/Object;", "",
        ".method public static t(Ljava/lang/String;)Ljava/lang/String;",
        "    .locals 2",
        "    invoke-static {}, Ljava/util/Locale;->getDefault()Ljava/util/Locale;",
        "    move-result-object v0",
        "    invoke-virtual {v0}, Ljava/util/Locale;->getLanguage()Ljava/lang/String;",
        "    move-result-object v0",
        '    const-string v1, "pt"',
        "    invoke-virtual {v1, v0}, Ljava/lang/String;->equalsIgnoreCase(Ljava/lang/String;)Z",
        "    move-result v0", "    if-eqz v0, :english",
    ]
    for index, (english, portuguese) in enumerate(used.items()):
        label = f":next_{index}"
        helper_lines.extend([
            f'    const-string v0, "{escape_smali(english)}"',
            "    invoke-virtual {p0, v0}, Ljava/lang/String;->equals(Ljava/lang/Object;)Z",
            "    move-result v0", f"    if-eqz v0, {label}",
            f'    const-string v0, "{escape_smali(portuguese)}"',
            "    return-object v0", label,
        ])
    helper_lines.extend(["    :english", "    return-object p0", ".end method", ""])
    helper.write_text("\n".join(helper_lines), encoding="utf-8")
    print(f"Classes processadas: {len(files)}; strings encontradas no glossário: {len(used)}; chamadas existentes: {already_patched}.")
    print("Regra: idioma Android 'pt' usa pt-BR; qualquer outro idioma mantém a string inglesa.")
    print("Tokens gráficos preservados:", ", ".join(sorted(protected_seen)) or "nenhum encontrado nas classes-alvo")


if __name__ == "__main__":
    main()
