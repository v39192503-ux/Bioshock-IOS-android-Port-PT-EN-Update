#!/usr/bin/env python3
"""Apply the project's BioShock label, version suffix and supplied launcher PNG."""
from __future__ import annotations
import argparse
import re
import xml.etree.ElementTree as ET
from pathlib import Path
from PIL import Image

ANDROID_NS = "http://schemas.android.com/apk/res/android"
ET.register_namespace("android", ANDROID_NS)
ANDROID = f"{{{ANDROID_NS}}}"


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("decoded_dir", type=Path)
    ap.add_argument("icon", type=Path, help="Original square PNG/WebP supplied by the user")
    ap.add_argument("--label", default="BioShock")
    ap.add_argument("--version-suffix", default="Port (cloud)")
    ap.add_argument("--edge-crop", type=float, default=0.03, help="Fraction cropped from each edge; 0.03 gives about 6.4%% zoom")
    ap.add_argument("--icon-size", type=int, default=192)
    args = ap.parse_args()
    root = args.decoded_dir.resolve()
    manifest_path = root / "AndroidManifest.xml"
    yml_path = root / "apktool.yml"
    if not manifest_path.is_file() or not yml_path.is_file():
        raise SystemExit("Diretório não parece ser um projeto decodificado pelo Apktool.")
    if not 0 <= args.edge_crop < 0.2:
        raise SystemExit("--edge-crop deve ser entre 0 e 0.20; use o padrão 0.03 para BioShock.")

    # Preserve a small, documented center crop so the visible BioShock artwork matches the reference scale.
    image = Image.open(args.icon).convert("RGBA")
    width, height = image.size
    crop = round(min(width, height) * args.edge_crop)
    left = (width - min(width, height)) // 2 + crop
    top = (height - min(width, height)) // 2 + crop
    right = (width + min(width, height)) // 2 - crop
    bottom = (height + min(width, height)) // 2 - crop
    image = image.crop((left, top, right, bottom)).resize((args.icon_size, args.icon_size), Image.Resampling.LANCZOS)
    icon_dir = root / "res" / "drawable-nodpi"
    icon_dir.mkdir(parents=True, exist_ok=True)
    icon_path = icon_dir / "ic_launcher.png"
    image.save(icon_path, format="PNG", optimize=True, compress_level=9)

    # Update only app/activity labels and launcher icon references in the manifest.
    tree = ET.parse(manifest_path)
    manifest = tree.getroot()
    app = manifest.find("application")
    if app is None:
        raise SystemExit("Manifesto sem <application>; nada foi alterado.")
    app.set(ANDROID + "label", args.label)
    app.set(ANDROID + "icon", "@drawable/ic_launcher")
    app.set(ANDROID + "roundIcon", "@drawable/ic_launcher")
    for element in app:
        if element.tag.rsplit("}", 1)[-1] in {"activity", "activity-alias"} and ANDROID + "label" in element.attrib:
            element.set(ANDROID + "label", args.label)
    tree.write(manifest_path, encoding="utf-8", xml_declaration=True)

    # Keep resource labels consistent if any code path references @string/app_name.
    values_dirs = [p for p in (root / "res").glob("values*") if p.is_dir()]
    found_app_name = False
    for values_dir in values_dirs:
        strings = values_dir / "strings.xml"
        if not strings.exists():
            continue
        t = ET.parse(strings); r = t.getroot(); changed = False
        for element in r.findall("string"):
            if element.get("name") == "app_name":
                element.text = args.label; changed = True; found_app_name = True
        if changed:
            t.write(strings, encoding="utf-8", xml_declaration=True)
    if not found_app_name:
        strings = root / "res" / "values" / "strings.xml"
        strings.parent.mkdir(parents=True, exist_ok=True)
        strings.write_text(f'<?xml version="1.0" encoding="utf-8"?>\n<resources><string name="app_name">{args.label}</string></resources>\n', encoding="utf-8")

    yml = yml_path.read_text(encoding="utf-8")
    match = re.search(r"(?m)^(\s*versionName:\s*)(.+?)\s*$", yml)
    if not match:
        raise SystemExit("Não encontrei versionName em apktool.yml.")
    base = match.group(2).strip().strip("\"'")
    suffix = args.version_suffix.strip()
    if suffix and base.endswith(suffix):
        version_name = base
    else:
        version_name = f"{base} {suffix}".strip()
    yml = yml[:match.start(2)] + version_name + yml[match.end(2):]
    yml_path.write_text(yml, encoding="utf-8")
    zoom = (min(width, height) / (min(width, height) - 2 * crop)) if crop else 1.0
    print(f"Rótulo={args.label}; versionName={version_name}; ícone={icon_path}; {args.icon_size}x{args.icon_size}; zoom visual={zoom:.4f}x")


if __name__ == "__main__":
    main()
