#!/usr/bin/env python3
"""BioShock Port APK patcher (PT-BR launcher translation + app name fix + stable signature).

  python3 patch_apk.py patch   NEW.apk [NEW2.apk ...] [--outdir out]
  python3 patch_apk.py inspect NEW.apk
  python3 patch_apk.py untranslated NEW.apk [--out candidates.json]
  python3 patch_apk.py extract-translations REFERENCE_PT.apk [--out data/translations_from_ref.json]
  python3 patch_apk.py init-key        (ONLY once; the key must never change between versions)
  python3 patch_apk.py check-sig FILE.apk

Requires: Python 3.8+ and `pip install cryptography`.  No Android SDK needed.
"""
import argparse, json, os, sys, zipfile, hashlib
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from bioshock_patcher import dexio, axml, apkio, translate
from bioshock_patcher.safety import protected_indices

def P(rel): return rel if os.path.isabs(rel) else os.path.join(HERE, rel)

def cfg_load(a): return translate.load_config(a.config)

def dex_names(z): return sorted(n for n in z.namelist() if n.endswith('.dex'))

def cmd_init_key(a):
    cfg = cfg_load(a); kp, cp = P(cfg['key_file']), P(cfg['cert_file'])
    if os.path.exists(kp) and not a.force:
        sys.exit('Key already exists (%s). Refusing to overwrite: a new key changes the app signature and '
                 'forces everyone to uninstall. Use --force only if you really want that.' % kp)
    key, cert = apkio.make_key(kp, cp)
    print('Created', kp, '\nSigner SHA-256:', apkio.cert_sha256(cert))

def cmd_inspect(a):
    z = zipfile.ZipFile(a.apk); cfg = cfg_load(a)
    mi = axml.manifest_info(z.read('AndroidManifest.xml'))
    print('manifest:', json.dumps(mi, ensure_ascii=False))
    print('arsc strings with "BioShock":', [s for s in axml.read_pool(z.read('resources.arsc'), 12) if 'BioShock' in s])
    sig = apkio.read_v2_cert_sha256(open(a.apk, 'rb').read())
    print('v2 signer sha256:', sig)
    table, _ = translate.load_translations(cfg)
    for n in dex_names(z):
        D = dexio.Dex(z.read(n)); hit = sum(1 for s in D.strs if s in table)
        print('%s: %d strings, %d classes, %d translation keys present, sections %s' %
              (n, D.ssz, D.csz, hit, ' '.join('%x' % t for t in sorted(D.secs))))

def cmd_untranslated(a):
    z = zipfile.ZipFile(a.apk); cfg = cfg_load(a); table, _ = translate.load_translations(cfg)
    blobs = [z.read(n) for n in dex_names(z)]
    out = translate.untranslated_candidates(blobs, table, cfg)
    json.dump(out, open(a.out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(len(out), 'candidate strings written to', a.out, '(entries with "risky" must NOT be translated)')

def cmd_extract(a):
    """Read EN->PT pairs from a reference APK that has a LocaleStrings.t(String) table (like v0.7.15 PT-EN)."""
    z = zipfile.ZipFile(a.apk); pairs = {}
    for n in dex_names(z):
        D = dexio.Dex(z.read(n))
        for c, m, mid, co in D.methods_code():
            if co and 'LocaleStrings' in c and m == 't':
                cs = [D.strs[i] for p, op, i in D.const_strings(co)]
                if cs and cs[0] in ('pt', 'pt-BR'): cs = cs[1:]
                pairs.update(dict(zip(cs[0::2], cs[1::2])))
    json.dump(pairs, open(a.out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(len(pairs), 'pairs written to', a.out)

def cmd_check_sig(a):
    cfg = cfg_load(a); key, cert = apkio.load_key(P(cfg['key_file']), P(cfg['cert_file']))
    b = open(a.apk, 'rb').read()
    print('valid v2 signature by our key:', apkio.verify_v2(b, cert), '| signer', apkio.read_v2_cert_sha256(b))

def patch_one(src, dst, cfg, table, key, cert, report_dir):
    z = zipfile.ZipFile(src); names = dex_names(z)
    blobs = {n: z.read(n) for n in names}
    usable, skipped = translate.filter_table(table, cfg, list(blobs.values()))
    replace = {}; stats = {'dex': {}, 'skipped': {k: v for k, v in skipped.items()}}
    for n, raw in blobs.items():
        D = dexio.Dex(raw)
        keep, dropped = translate.protect_filter(usable, cfg, raw)
        for k, why in dropped.items(): stats['skipped'].setdefault('protected in %s: %s' % (n, why), []).append(k)
        changed = dexio.select_changes(D, keep, log=lambda s: None)
        if not changed: stats['dex'][n] = 0; continue
        new = dexio.patch_dex(raw, changed)
        errs = dexio.verify_dex(raw, new, {D.strs[i]: t for i, t in changed.items()})
        if errs: sys.exit('VERIFY FAILED for %s: %s' % (n, errs[:5]))
        replace[n] = new; stats['dex'][n] = len(changed)
    man = z.read('AndroidManifest.xml'); arsc = z.read('resources.arsc')
    lab = cfg.get('label_replacements', {})
    man2, c1 = axml.patch_axml(man, lab)
    # Resource strings are translated only after the same format/logic safety filters.
    protected_texts = set()
    for raw in blobs.values():
        D = dexio.Dex(raw)
        for idx in protected_indices(raw, cfg.get('launcher_class_prefix', 'Lcom/bioshockport/')):
            if idx < len(D.strs):
                protected_texts.add(D.strs[idx])
    resource_table = {k: v for k, v in usable.items() if k not in protected_texts}
    resource_replacements = dict(resource_table); resource_replacements.update(lab)
    arsc2, c2 = axml.patch_arsc(arsc, resource_replacements)
    replace['AndroidManifest.xml'] = man2; replace['resources.arsc'] = arsc2
    resource_xml_changed = {}
    for resource_name in z.namelist():
        if not (resource_name.startswith('res/') and resource_name.endswith('.xml')):
            continue
        try:
            original_xml = z.read(resource_name)
            patched_xml, changed_count = axml.patch_axml(original_xml, resource_table)
            if changed_count:
                replace[resource_name] = patched_xml
                resource_xml_changed[resource_name] = changed_count
        except Exception:
            # Unknown or styled XML pools are left byte-for-byte untouched.
            continue
    mi = axml.manifest_info(man2); stats['labels_after'] = sorted(set(mi['labels'])); stats['versionName'] = mi['versionName']; stats['versionCode'] = mi.get('versionCode'); stats['versionCodeMajor'] = mi.get('versionCodeMajor')
    stats['resource_strings_replaced'] = {'manifest_labels': c1, 'resources_arsc': c2}
    stats['resource_xml_strings_replaced'] = resource_xml_changed
    if (mi['minSdk'] or 0) < 24: print('WARNING: minSdk < 24 - v2-only signing may not install on old Android; add v1 signing.')
    entries = apkio.rebuild_apk(src, replace)
    local, cd, n = apkio.build_zip(entries)
    signed = apkio.sign_v2(local, cd, n, key, cert)
    if not apkio.verify_v2(signed, cert): sys.exit('signature self-check failed')
    open(dst, 'wb').write(signed)
    # post-check: reopen output
    zz = zipfile.ZipFile(dst); assert zz.testzip() is None
    stats['output'] = os.path.basename(dst); stats['signer_sha256'] = apkio.cert_sha256(cert)
    stats['translations_applied'] = sum(stats['dex'].values())
    rp = os.path.join(report_dir, os.path.basename(dst) + '.report.json')
    json.dump(stats, open(rp, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    return stats

def cmd_patch(a):
    cfg = cfg_load(a); kp, cp = P(cfg['key_file']), P(cfg['cert_file'])
    if not os.path.exists(kp):
        sys.exit('No signing key at %s. Run `python3 patch_apk.py init-key` ONCE (or copy the original key '
                 'there). Never create a different key for later versions.' % kp)
    key, cert = apkio.load_key(kp, cp)
    table, _ = translate.load_translations(cfg, a.translations)
    os.makedirs(a.outdir, exist_ok=True); os.makedirs(os.path.join(a.outdir, 'reports'), exist_ok=True)
    for src in a.apk:
        base = os.path.basename(src)
        dst = os.path.join(a.outdir, base[:-4] + cfg.get('output_suffix', '-PT-BR') + '.apk')
        st = patch_one(src, dst, cfg, table, key, cert, os.path.join(a.outdir, 'reports'))
        print('%s -> %s\n  translations applied: %d  skipped for safety: %s\n  labels now: %s  versionName: %s\n  signer: %s' % (
            base, os.path.basename(dst), st['translations_applied'],
            {k: len(v) for k, v in st['skipped'].items()}, st['labels_after'], st['versionName'], st['signer_sha256'][:16] + '…'))

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--config', default=os.path.join(HERE, 'data', 'config.json'))
    sp = ap.add_subparsers(dest='cmd', required=True)
    s = sp.add_parser('patch'); s.add_argument('apk', nargs='+'); s.add_argument('--outdir', default='out')
    s.add_argument('--translations', nargs='*', default=[], help='extra translation JSON files (lowest priority)'); s.set_defaults(f=cmd_patch)
    s = sp.add_parser('inspect'); s.add_argument('apk'); s.set_defaults(f=cmd_inspect)
    s = sp.add_parser('untranslated'); s.add_argument('apk'); s.add_argument('--out', default='untranslated_candidates.json'); s.set_defaults(f=cmd_untranslated)
    s = sp.add_parser('extract-translations'); s.add_argument('apk'); s.add_argument('--out', default='translations_from_reference.json'); s.set_defaults(f=cmd_extract)
    s = sp.add_parser('init-key'); s.add_argument('--force', action='store_true'); s.set_defaults(f=cmd_init_key)
    s = sp.add_parser('check-sig'); s.add_argument('apk'); s.set_defaults(f=cmd_check_sig)
    a = ap.parse_args(); a.f(a)

if __name__ == '__main__':
    main()
