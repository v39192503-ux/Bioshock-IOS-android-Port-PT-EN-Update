"""Binary AndroidManifest.xml / resources.arsc string-pool editing."""
import struct

def read_pool(b, start):
    t, hs, sz, sc, stc, fl, ss, ssx = struct.unpack_from('<HHIIIIII', b, start)
    utf8 = bool(fl & 0x100)
    offs = struct.unpack_from('<%dI' % sc, b, start + hs)
    res = []; base = start + ss
    for of in offs:
        p = base + of
        if utf8:
            l = b[p]; p += 1 if not l & 0x80 else 2
            l = b[p]; p += 1
            if l & 0x80: l = ((l & 0x7f) << 8) | b[p]; p += 1
            res.append(b[p:p + l].decode('utf-8', 'replace'))
        else:
            l, = struct.unpack_from('<H', b, p); p += 2
            if l & 0x8000:
                l2, = struct.unpack_from('<H', b, p); p += 2; l = ((l & 0x7fff) << 16) | l2
            res.append(b[p:p + l * 2].decode('utf-16le', 'replace'))
    return res

def replace_pool(b, start, repl):
    """repl: {old_string: new_string}. Returns (new_bytes, number_replaced)."""
    t, hs, sz, sc, stc, fl, ss, ssx = struct.unpack_from('<HHIIIIII', b, start)
    if t != 1 or stc != 0: raise ValueError('unsupported string pool (styles)')
    utf8 = bool(fl & 0x100)
    strs = read_pool(b, start)
    new = [repl.get(s, s) for s in strs]
    changed = sum(1 for a, c in zip(strs, new) if a != c)
    if not changed: return b, 0
    data = bytearray(); offs = []
    def v(n): return bytes([n]) if n < 0x80 else bytes([(n >> 8) | 0x80, n & 0xff])
    for s in new:
        offs.append(len(data))
        if utf8:
            e = s.encode('utf-8'); data += v(len(s.encode('utf-16-le')) // 2) + v(len(e)) + e + b'\0'
        else:
            n = len(s)
            data += struct.pack('<H', n) if n < 0x8000 else struct.pack('<HH', (n >> 16) | 0x8000, n & 0xffff)
            data += s.encode('utf-16-le') + b'\0\0'
    while len(data) % 4: data.append(0)
    newss = hs + 4 * sc
    chunk = (struct.pack('<HHIIIIII', t, hs, newss + len(data), sc, 0, fl, newss, 0) + b'\0' * (hs - 28)
             + struct.pack('<%dI' % sc, *offs) + bytes(data))
    return b[:start] + chunk + b[start + sz:], changed

def patch_axml(b, repl):
    nb, c = replace_pool(b, 8, repl); nb = bytearray(nb); struct.pack_into('<I', nb, 4, len(nb)); return bytes(nb), c

def patch_arsc(b, repl):
    nb, c = replace_pool(b, 12, repl); nb = bytearray(nb); struct.pack_into('<I', nb, 4, len(nb)); return bytes(nb), c

def manifest_info(b):
    """Return dict with labels, versionName, minSdk, targetSdk, package (best effort)."""
    sp = read_pool(b, 8); o = 8
    _, hs, sz = struct.unpack_from('<HHI', b, o); o += sz
    info = {'labels': [], 'versionName': None, 'minSdk': None, 'targetSdk': None, 'package': None,
            'extractNativeLibs': None, 'versionCode': None, 'versionCodeMajor': None}
    while o < len(b):
        t, hs, sz = struct.unpack_from('<HHI', b, o)
        if t == 0x0102:
            ns, nm, ast, asz, ac = struct.unpack_from('<IIHHH', b, o + 16); at = o + 16 + ast
            for i in range(ac):
                ans, anm, raw, vsz, r0, vt, vd = struct.unpack_from('<IIIHBBI', b, at + 20 * i)
                an = sp[anm]
                if an == 'label' and vt == 3: info['labels'].append(sp[vd])
                elif an == 'versionName': info['versionName'] = sp[vd] if vt == 3 else None
                elif an == 'versionCode': info['versionCode'] = vd
                elif an == 'versionCodeMajor': info['versionCodeMajor'] = vd
                elif an == 'package': info['package'] = sp[vd] if vt == 3 else None
                elif an == 'minSdkVersion': info['minSdk'] = vd
                elif an == 'targetSdkVersion': info['targetSdk'] = vd
                elif an == 'extractNativeLibs': info['extractNativeLibs'] = bool(vd)
        o += sz
    return info
