#!/usr/bin/env python3
"""List launcher/port const-string values not covered by the supplied glossary."""
from __future__ import annotations
import argparse
import json
from pathlib import Path
import re
from localize_ui import CONST_RE, PROTECTED_TOKENS, find_targets, unescape_smali


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("decoded_dir", type=Path)
    ap.add_argument("glossary", type=Path)
    ap.add_argument("--output", type=Path, help="Write machine-readable JSON report")
    args = ap.parse_args()
    translations = json.loads(args.glossary.read_text(encoding="utf-8"))
    keys = {unescape_smali(k) for k in translations}
    found: dict[str, list[str]] = {}
    protected: set[str] = set()
    for file in find_targets(args.decoded_dir.resolve()):
        for line in file.read_text(encoding="utf-8").splitlines():
            match = CONST_RE.match(line)
            if not match:
                continue
            value = unescape_smali(match.group("literal"))
            if value in PROTECTED_TOKENS:
                protected.add(value)
            elif value not in keys and value.strip():
                found.setdefault(value, []).append(f"{file.name}:{value[:80]}")
    report = {"unmapped_strings": sorted(found), "protected_graphics_tokens": sorted(protected),
              "unmapped_count": len(found)}
    text = json.dumps(report, ensure_ascii=False, indent=2)
    if args.output:
        args.output.write_text(text + "\n", encoding="utf-8")
    print(text)
    print("Traduza as strings relevantes do launcher/port e repita a auditoria; não altere código/valores do jogo.")


if __name__ == "__main__":
    main()
