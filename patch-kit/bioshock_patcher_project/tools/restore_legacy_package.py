#!/usr/bin/env python3
"""Restore the BioShock cloud application ID in a newer upstream APK pair.
Only the Android package ID and its log-provider authority are changed. The
versionName/versionCode and all DEX/native code remain untouched.
"""
import argparse, os, sys, zipfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from bioshock_patcher.axml import patch_axml, manifest_info, read_pool

OLD = 'com.bioshockport.app'
NEW = 'com.bioshockport.cloud'
OLD_AUTH = OLD + '.log'
NEW_AUTH = NEW + '.log'

def transform(src: Path, dst: Path):
    with zipfile.ZipFile(src, 'r') as zin:
        entries = [(i, zin.read(i.filename)) for i in zin.infolist()]
    found_manifest = found_arsc = False
    out = []
    for info, data in entries:
        if info.filename == 'AndroidManifest.xml':
            before = manifest_info(data)
            if before.get('package') != OLD:
                raise SystemExit(f'{src.name}: expected package {OLD}, got {before.get("package")}')
            data, _ = patch_axml(data, {OLD: NEW, OLD_AUTH: NEW_AUTH})
            after = manifest_info(data)
            if after.get('package') != NEW:
                raise SystemExit(f'{src.name}: manifest package rewrite failed: {after.get("package")}')
            if after.get('versionCode', 0) <= 993:
                raise SystemExit(f'{src.name}: versionCode does not advance installed v0.9.93')
            found_manifest = True
        elif info.filename == 'resources.arsc':
            old = OLD.encode('utf-16le'); new = NEW.encode('utf-16le')
            count = data.count(old)
            if count != 1:
                raise SystemExit(f'{src.name}: expected one resource package header reference, found {count}')
            data = data.replace(old, new + b'\0' * (len(old) - len(new)), 1)
            found_arsc = True
        out.append((info, data))
    if not found_manifest or not found_arsc:
        raise SystemExit(f'{src.name}: missing manifest or resources.arsc')
    dst.parent.mkdir(parents=True, exist_ok=True)
    tmp = dst.with_suffix(dst.suffix + '.tmp')
    with zipfile.ZipFile(tmp, 'w') as zout:
        for info, data in out:
            zout.writestr(info, data, compress_type=info.compress_type)
    os.replace(tmp, dst)
    with zipfile.ZipFile(dst) as z:
        m = manifest_info(z.read('AndroidManifest.xml'))
        arsc = z.read('resources.arsc')
        if m.get('package') != NEW or OLD.encode('utf-16le') in arsc:
            raise SystemExit(f'{dst.name}: post-write package verification failed')
        if NEW_AUTH not in [s for s in read_pool(z.read('AndroidManifest.xml'), 8)]:
            raise SystemExit(f'{dst.name}: provider authority not restored')
    print(f'PASS: {dst.name}: package={NEW}; version={m["versionName"]}; versionCode={m["versionCode"]}')

def main():
    ap=argparse.ArgumentParser(); ap.add_argument('apks',nargs='+'); ap.add_argument('--outdir',required=True); a=ap.parse_args()
    out=Path(a.outdir)
    for raw in a.apks:
        src=Path(raw); transform(src,out/src.name)
if __name__=='__main__': main()
