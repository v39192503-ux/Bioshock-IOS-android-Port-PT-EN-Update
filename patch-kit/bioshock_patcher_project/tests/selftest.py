#!/usr/bin/env python3
"""Self-test: patch an APK into a temp dir and run independent checks.
   python3 tests/selftest.py path/to/NEW.apk"""
import sys, os, zipfile, tempfile, struct, subprocess
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, HERE)
from bioshock_patcher import apkio, dexio, axml, safety, translate

def main(apk):
    cfg = translate.load_config(os.path.join(HERE, 'data', 'config.json'))
    key, cert = apkio.load_key(os.path.join(HERE, cfg['key_file']), os.path.join(HERE, cfg['cert_file']))
    out = tempfile.mkdtemp()
    subprocess.check_call([sys.executable, os.path.join(HERE, 'patch_apk.py'), 'patch', apk, '--outdir', out], stdout=subprocess.DEVNULL)
    dst = os.path.join(out, os.path.basename(apk)[:-4] + cfg['output_suffix'] + '.apk')
    b = open(dst, 'rb').read(); z = zipfile.ZipFile(dst); zo = zipfile.ZipFile(apk); ok = True
    def check(name, cond):
        nonlocal ok; ok &= bool(cond); print(('PASS ' if cond else 'FAIL ') + name)
    check('zip is valid', z.testzip() is None)
    check('v2 signature valid and made by the project key', apkio.verify_v2(b, cert))
    check('same entry list as the original', [i.filename for i in z.infolist() if not i.filename.startswith('META-INF/')] ==
          [i.filename for i in zo.infolist() if not i.filename.startswith('META-INF/')])
    bad = [i.filename for i in z.infolist() if i.compress_type == 0 and
           (i.header_offset + 30 + len(i.filename.encode()) + struct.unpack_from('<H', b, i.header_offset + 28)[0]) % 4]
    check('stored entries 4-byte aligned', not bad)
    check('native libraries untouched', all(z.read(n) == zo.read(n) for n in zo.namelist() if n.startswith('lib/')))
    for n in [n for n in zo.namelist() if n.endswith('.dex')]:
        O = dexio.Dex(zo.read(n)); N = dexio.Dex(z.read(n))
        changed = {s: t for s, t in zip(O.strs, [None] * 0)} if False else None
        check('%s: methods/types identical' % n, all(O.method(i) == N.method(i) for i in range(O.msz)) and O.tsz == N.tsz)
        ro = safety.risky_strings(zo.read(n), list(O.strs)); rn = safety.risky_strings(z.read(n), list(N.strs))
        check('%s: strings used by logic unchanged' % n, set(ro) == set(rn) and all(k in N.strs for k in ro))
    mi = axml.manifest_info(z.read('AndroidManifest.xml')); mo = axml.manifest_info(zo.read('AndroidManifest.xml'))
    check('package/versionName/versionCode unchanged', tuple(mi.get(k) for k in ('package','versionName','versionCode','versionCodeMajor')) == tuple(mo.get(k) for k in ('package','versionName','versionCode','versionCodeMajor')))
    print('labels:', sorted(set(mo['labels'])), '->', sorted(set(mi['labels'])))
    sys.exit(0 if ok else 1)

if __name__ == '__main__':
    main(sys.argv[1])
