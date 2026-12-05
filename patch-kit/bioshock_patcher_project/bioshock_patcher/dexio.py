"""Dex reader / string patcher / verifier (pure Python, no external tools).

How the translation works
-------------------------
The launcher UI of the port is built in code, with English text stored as string
constants in the .dex string table.  We replace the *contents* of selected strings
(English -> Portuguese).  The dex format requires the string table to be sorted and
unique, so after changing contents we re-sort it, remap every string index in the file
(type_ids, proto_ids, field_ids, method_ids, class_defs, const-string instructions,
debug info, annotations, static values), rebuild the data section, and recompute the
header checksum + SHA-1.  Code, class and method structure are untouched.
"""
import struct, hashlib, zlib

class Unsupported(Exception):
    pass

# ---------------------------------------------------------------- primitives
def u32(b, o): return struct.unpack_from('<I', b, o)[0]
def u16(b, o): return struct.unpack_from('<H', b, o)[0]

def uleb(b, o):
    r = 0; s = 0
    while True:
        c = b[o]; o += 1
        r |= (c & 0x7f) << s; s += 7
        if not c & 0x80: return r, o

def sleb(b, o):
    r = 0; s = 0
    while True:
        c = b[o]; o += 1
        r |= (c & 0x7f) << s; s += 7
        if not c & 0x80:
            if c & 0x40: r -= 1 << s
            return r, o

def enc_uleb(v):
    o = bytearray()
    while True:
        c = v & 0x7f; v >>= 7
        if v: o.append(c | 0x80)
        else: o.append(c); return bytes(o)

def enc_sleb(v):
    o = bytearray()
    while True:
        c = v & 0x7f; v >>= 7
        if (v == 0 and not c & 0x40) or (v == -1 and c & 0x40):
            o.append(c); return bytes(o)
        o.append(c | 0x80)

def mutf8_enc(s):
    out = bytearray()
    for ch in s:
        if ord(ch) >= 0x10000: raise Unsupported('non-BMP character in translation')
        out += b'\xc0\x80' if ch == '\0' else ch.encode('utf-8')
    return bytes(out)

KEY = lambda s: s.encode('utf-16-be', 'surrogatepass')   # dex sort order

# Dalvik instruction sizes in 16-bit units
SZ = [1] * 256
def _r(a, z, n):
    for i in range(a, z + 1): SZ[i] = n
for _op, _n in {0x02:2,0x03:3,0x05:2,0x06:3,0x08:2,0x09:3,0x13:2,0x14:3,0x15:2,0x16:2,0x17:3,
                0x18:5,0x19:2,0x1a:2,0x1b:3,0x1c:2,0x1f:2,0x20:2,0x22:2,0x23:2,0x24:3,0x25:3,
                0x26:3,0x29:2,0x2a:3,0x2b:3,0x2c:3,0xfa:4,0xfb:4,0xfc:3,0xfd:3,0xfe:2,0xff:2}.items():
    SZ[_op] = _n
_r(0x2d,0x3d,2); _r(0x44,0x6d,2); _r(0x6e,0x72,3); _r(0x74,0x78,3); _r(0x90,0xaf,2); _r(0xd0,0xe2,2)
INVOKES = (0x6e,0x6f,0x70,0x71,0x72,0x74,0x75,0x76,0x77,0x78)

def iter_insns(b, off, units):
    """yield (file_offset, opcode, size_in_units); payload pseudo-instructions are skipped."""
    p = off; end = off + units * 2
    while p < end:
        w = u16(b, p); op = w & 0xff
        if op == 0 and w != 0:
            if w == 0x0100: n = 4 + u16(b, p + 2) * 2
            elif w == 0x0200: n = 2 + u16(b, p + 2) * 4
            elif w == 0x0300: n = 4 + (u16(b, p + 2) * u32(b, p + 4) + 1) // 2
            else: n = 1
            yield p, 0, n; p += n * 2; continue
        n = SZ[op]; yield p, op, n; p += n * 2

def code_item_len(b, co):
    units = u32(b, co + 12); tries = u16(b, co + 6)
    p = co + 16 + units * 2
    if not tries: return p - co
    if units % 2: p += 2
    p += tries * 8
    cnt, p = uleb(b, p)
    for _ in range(cnt):
        sz, p = sleb(b, p)
        for _ in range(abs(sz)):
            _, p = uleb(b, p); _, p = uleb(b, p)
        if sz <= 0: _, p = uleb(b, p)
    return p - co

# ---------------------------------------------------------------- reader
class Dex:
    def __init__(s, data):
        b = s.b = bytes(data)
        if b[:4] != b'dex\n' or not (b'035' <= b[4:7] <= b'039'):
            raise Unsupported('unsupported dex version %r' % b[:8])
        s.ssz, s.soff = struct.unpack_from('<II', b, 56)
        s.tsz, s.toff = struct.unpack_from('<II', b, 64)
        s.psz, s.poff = struct.unpack_from('<II', b, 72)
        s.fsz, s.foff = struct.unpack_from('<II', b, 80)
        s.msz, s.moff = struct.unpack_from('<II', b, 88)
        s.csz, s.coff = struct.unpack_from('<II', b, 96)
        s.data_size, s.data_off = struct.unpack_from('<II', b, 104)
        s.sdoff = [u32(b, s.soff + 4 * i) for i in range(s.ssz)]
        s.raw = []; s.strs = []
        for o in s.sdoff:
            ln, o2 = uleb(b, o); e = b.index(b'\0', o2)
            s.raw.append(b[o:e + 1]); s.strs.append(b[o2:e].decode('utf-8', 'surrogatepass'))
        mo = u32(b, 52); mc = u32(b, mo); s.secs = {}
        for i in range(mc):
            t, _, c, o = struct.unpack_from('<HHII', b, mo + 4 + 12 * i); s.secs[t] = (c, o)
    def type_name(s, i): return s.strs[u32(s.b, s.toff + 4 * i)]
    def method(s, i):
        o = s.moff + 8 * i
        return (s.type_name(u16(s.b, o)), s.strs[u32(s.b, o + 4)], u16(s.b, o + 2))
    def classes(s):
        for i in range(s.csz):
            o = s.coff + 32 * i
            yield s.type_name(u32(s.b, o)), u32(s.b, o + 24)
    def methods_code(s):
        """yield (class, method_name, method_idx, code_off) for every encoded method."""
        b = s.b
        for cname, cdo in s.classes():
            if not cdo: continue
            p = cdo
            sf, p = uleb(b, p); inf, p = uleb(b, p); dm, p = uleb(b, p); vm, p = uleb(b, p)
            for _ in range(sf + inf): _, p = uleb(b, p); _, p = uleb(b, p)
            for cnt in (dm, vm):
                mid = 0
                for _ in range(cnt):
                    d, p = uleb(b, p); mid += d
                    _, p = uleb(b, p); co, p = uleb(b, p)
                    yield cname, s.method(mid)[1], mid, co
    def const_strings(s, co):
        b = s.b; out = []
        for p, op, n in iter_insns(b, co + 16, u32(b, co + 12)):
            if op == 0x1a: out.append((p, op, u16(b, p + 2)))
            elif op == 0x1b: out.append((p, op, u32(b, p + 2)))
        return out
    def code_offsets(s):
        seen = set(); out = []
        for _, _, _, co in s.methods_code():
            if co and co not in seen: seen.add(co); out.append(co)
        return out

# ---------------------------------------------------------------- patcher
def select_changes(D, trans, log=print):
    """Return {old_string_index: new_text}. Skips collisions with existing strings."""
    existing = set(D.strs); used = set(); changed = {}
    for i, t in enumerate(D.strs):
        nt = trans.get(t)
        if nt is None or nt == t: continue
        if nt in existing or nt in used:
            log('  skip (collides with an existing string): %r' % t[:60]); continue
        try: mutf8_enc(nt)
        except Unsupported: log('  skip (non-BMP char): %r' % t[:60]); continue
        used.add(nt); changed[i] = nt
    return changed

def patch_dex(data, changed_by_index):
    """changed_by_index: {string_index: new_text}.  Returns new dex bytes."""
    D = Dex(data); b = D.b; n = D.ssz
    raw = list(D.raw); newtxt = list(D.strs)
    for i, nt in changed_by_index.items():
        newtxt[i] = nt
        raw[i] = enc_uleb(len(nt)) + mutf8_enc(nt) + b'\0'
    if len(set(newtxt)) != n: raise Unsupported('duplicate strings after patch')
    order = sorted(range(n), key=lambda i: KEY(newtxt[i]))
    remap = [0] * n
    for new, old in enumerate(order): remap[old] = new
    secs = D.secs
    known = {0,1,2,3,4,5,6,7,8,0x1000,0x1001,0x1002,0x1003,0x2000,0x2001,0x2002,0x2003,0x2004,0x2005,0x2006,0xF000}
    for t in secs:
        if t not in known: raise Unsupported('unknown dex section 0x%x' % t)
    fixed_end = D.coff + 32 * D.csz
    for t in (7, 8):
        if t in secs: fixed_end = max(fixed_end, secs[t][1] + secs[t][0] * (4 if t == 7 else 8))
    if D.data_off < fixed_end or D.data_off % 4: raise Unsupported('unexpected data_off')
    out = bytearray(b[:D.data_off])
    def w32(o, v): struct.pack_into('<I', out, o, v)
    # fixed sections: string-index remaps
    for i in range(D.tsz): w32(D.toff + 4*i, remap[u32(b, D.toff + 4*i)])
    for i in range(D.psz): w32(D.poff + 12*i, remap[u32(b, D.poff + 12*i)])
    for i in range(D.fsz): w32(D.foff + 8*i + 4, remap[u32(b, D.foff + 8*i + 4)])
    for i in range(D.msz): w32(D.moff + 8*i + 4, remap[u32(b, D.moff + 8*i + 4)])
    for i in range(D.csz):
        o = D.coff + 32*i + 16; v = u32(b, o)
        if v != 0xffffffff: w32(o, remap[v])
    buf = out
    def at(): return len(buf)
    def align(a):
        while at() % a: buf.append(0)
    new_secs = {}
    # ---- code items (copied raw, const-string operands remapped)
    code_offs = sorted(D.code_offsets())
    if len(code_offs) != secs.get(0x2001, (0, 0))[0]: raise Unsupported('code item count mismatch')
    code_map = {}; align(4)
    if code_offs: new_secs[0x2001] = (len(code_offs), at())
    for co in code_offs:
        align(4); code_map[co] = at()
        ln = code_item_len(b, co); item = bytearray(b[co:co + ln])
        for p, op, sz in iter_insns(b, co + 16, u32(b, co + 12)):
            q = p - co
            if op == 0x1a:
                v = remap[u16(b, p + 2)]
                if v > 0xffff: raise Unsupported('string index overflow')
                struct.pack_into('<H', item, q + 2, v)
            elif op == 0x1b: struct.pack_into('<I', item, q + 2, remap[u32(b, p + 2)])
        buf.extend(item)
    code_item_pos = list(code_map.values())
    # ---- debug info
    def p1(o):
        v, o = uleb(b, o); v -= 1
        if v >= 0: v = remap[v]
        return enc_uleb(v + 1), o
    dbg_map = {}
    if 0x2003 in secs:
        c, o = secs[0x2003]; new_secs[0x2003] = (c, at())
        for _ in range(c):
            dbg_map[o] = at()
            ls, o = uleb(b, o); np_, o = uleb(b, o); buf.extend(enc_uleb(ls) + enc_uleb(np_))
            for _ in range(np_): e, o = p1(o); buf.extend(e)
            while True:
                op = b[o]; o += 1; buf.append(op)
                if op == 0: break
                if op == 1: v, o = uleb(b, o); buf.extend(enc_uleb(v))
                elif op == 2: v, o = sleb(b, o); buf.extend(enc_sleb(v))
                elif op == 3:
                    v, o = uleb(b, o); buf.extend(enc_uleb(v)); e, o = p1(o); buf.extend(e)
                    v, o = uleb(b, o); buf.extend(enc_uleb(v))
                elif op == 4:
                    v, o = uleb(b, o); buf.extend(enc_uleb(v)); e, o = p1(o); buf.extend(e)
                    v, o = uleb(b, o); buf.extend(enc_uleb(v)); e, o = p1(o); buf.extend(e)
                elif op in (5, 6): v, o = uleb(b, o); buf.extend(enc_uleb(v))
                elif op == 9: e, o = p1(o); buf.extend(e)
    # ---- type lists
    tl_map = {}
    if 0x1001 in secs:
        c, o = secs[0x1001]; align(4); new_secs[0x1001] = (c, at())
        for _ in range(c):
            o = (o + 3) & ~3; ln = 4 + 2 * u32(b, o); align(4); tl_map[o] = at()
            buf.extend(b[o:o + ln]); o += ln
    # ---- string data
    new_secs[0x2002] = (n, at()); soffs = [0] * n
    for new in range(n): soffs[new] = at(); buf.extend(raw[order[new]])
    # ---- encoded values / annotations
    def ev(o):
        hdr = b[o]; t = hdr & 0x1f; arg = hdr >> 5; o += 1
        if t == 0x17:
            nw = remap[int.from_bytes(b[o:o + arg + 1], 'little')]; nb = max(1, (nw.bit_length() + 7) // 8)
            return bytes([0x17 | ((nb - 1) << 5)]) + nw.to_bytes(nb, 'little'), o + arg + 1
        if t in (0x1e, 0x1f): return bytes([hdr]), o
        if t == 0x1c:
            sz, o = uleb(b, o); r = bytearray([hdr]) + enc_uleb(sz)
            for _ in range(sz): e, o = ev(o); r += e
            return bytes(r), o
        if t == 0x1d:
            e, o = ann(o); return bytes([hdr]) + e, o
        return bytes([hdr]) + b[o:o + arg + 1], o + arg + 1
    def ann(o):
        ti, o = uleb(b, o); sz, o = uleb(b, o); els = []
        for _ in range(sz):
            ni, o = uleb(b, o); e, o = ev(o); els.append((remap[ni], e))
        els.sort(key=lambda x: x[0])
        r = bytearray(enc_uleb(ti) + enc_uleb(sz))
        for ni, e in els: r += enc_uleb(ni) + e
        return bytes(r), o
    ann_map = {}
    if 0x2004 in secs:
        c, o = secs[0x2004]; new_secs[0x2004] = (c, at())
        for _ in range(c):
            ann_map[o] = at(); vis = b[o]; e, o = ann(o + 1); buf.append(vis); buf.extend(e)
    # ---- class data (code_off remapped, re-encoded)
    cd_map = {}
    if 0x2000 in secs:
        c, o = secs[0x2000]; new_secs[0x2000] = (c, at())
        for _ in range(c):
            s0 = o; cd_map[s0] = at()
            cnts = []
            for _ in range(4): v, o = uleb(b, o); cnts.append(v)
            sf, inf, dm, vm = cnts; buf.extend(b''.join(enc_uleb(v) for v in cnts))
            for _ in range(sf + inf):
                v, o = uleb(b, o); buf.extend(enc_uleb(v)); v, o = uleb(b, o); buf.extend(enc_uleb(v))
            for cnt in (dm, vm):
                for _ in range(cnt):
                    v, o = uleb(b, o); buf.extend(enc_uleb(v)); v, o = uleb(b, o); buf.extend(enc_uleb(v))
                    co, o = uleb(b, o); buf.extend(enc_uleb(code_map[co] if co else 0))
    # ---- encoded arrays
    ea_map = {}
    if 0x2005 in secs:
        c, o = secs[0x2005]; new_secs[0x2005] = (c, at())
        for _ in range(c):
            ea_map[o] = at(); sz, o = uleb(b, o); r = bytearray(enc_uleb(sz))
            for _ in range(sz): e, o = ev(o); r += e
            buf.extend(r)
    # ---- annotation sets / ref lists / directories
    as_map = {}
    if 0x1003 in secs:
        c, o = secs[0x1003]; align(4); new_secs[0x1003] = (c, at())
        for _ in range(c):
            o = (o + 3) & ~3; sz = u32(b, o); align(4); as_map[o] = at()
            buf.extend(struct.pack('<I', sz))
            for k in range(sz): buf.extend(struct.pack('<I', ann_map[u32(b, o + 4 + 4*k)]))
            o += 4 + 4 * sz
    rl_map = {}
    if 0x1002 in secs:
        c, o = secs[0x1002]; align(4); new_secs[0x1002] = (c, at())
        for _ in range(c):
            o = (o + 3) & ~3; sz = u32(b, o); align(4); rl_map[o] = at()
            buf.extend(struct.pack('<I', sz))
            for k in range(sz):
                v = u32(b, o + 4 + 4*k); buf.extend(struct.pack('<I', as_map[v] if v else 0))
            o += 4 + 4 * sz
    ad_map = {}
    if 0x2006 in secs:
        c, o = secs[0x2006]; align(4); new_secs[0x2006] = (c, at())
        for _ in range(c):
            o = (o + 3) & ~3; align(4); ad_map[o] = at()
            cl, fs, ms, ps = struct.unpack_from('<4I', b, o)
            buf.extend(struct.pack('<4I', as_map[cl] if cl else 0, fs, ms, ps))
            q = o + 16
            for k in range(fs + ms):
                idx, off = struct.unpack_from('<2I', b, q + 8*k); buf.extend(struct.pack('<2I', idx, as_map[off]))
            q += 8 * (fs + ms)
            for k in range(ps):
                idx, off = struct.unpack_from('<2I', b, q + 8*k); buf.extend(struct.pack('<2I', idx, rl_map[off]))
            o = q + 8 * ps
    if 0xF000 in secs:      # hiddenapi flags: self-relative, copied verbatim
        c, o = secs[0xF000]; align(4); new_secs[0xF000] = (c, at())
        sz = u32(b, o); buf.extend(b[o:o + sz])
    # ---- map list
    align(4); map_off = at()
    ent = [(0, 1, 0), (1, D.ssz, D.soff), (2, D.tsz, D.toff), (3, D.psz, D.poff),
           (4, D.fsz, D.foff), (5, D.msz, D.moff), (6, D.csz, D.coff)]
    for t in (7, 8):
        if t in secs: ent.append((t,) + secs[t])
    for t, (c, off) in new_secs.items(): ent.append((t, c, off))
    ent.append((0x1000, 1, map_off)); ent.sort(key=lambda e: e[2])
    buf.extend(struct.pack('<I', len(ent)))
    for t, c, off in ent: buf.extend(struct.pack('<HHII', t, 0, c, off))
    # ---- offset fix-ups
    for i in range(D.psz):
        o = D.poff + 12*i + 8; v = u32(b, o)
        if v: w32(o, tl_map[v])
    for i in range(D.csz):
        o = D.coff + 32 * i
        for off, mp in ((12, tl_map), (20, ad_map), (24, cd_map), (28, ea_map)):
            v = u32(b, o + off)
            if v: w32(o + off, mp[v])
    if 7 in secs:
        for i in range(secs[7][0]):
            o = secs[7][1] + 4 * i; w32(o, ea_map[u32(b, o)])
    for old, new in code_map.items():
        v = u32(b, old + 8)
        if v: w32(new + 8, dbg_map[v])
    for new in range(n): w32(D.soff + 4 * new, soffs[new])
    w32(32, len(buf)); w32(52, map_off); w32(104, len(buf) - D.data_off)
    buf[12:32] = hashlib.sha1(bytes(buf[32:])).digest()
    w32(8, zlib.adler32(bytes(buf[12:])) & 0xffffffff)
    return bytes(buf)

# ---------------------------------------------------------------- verifier
def verify_dex(old_data, new_data, changed_text):
    """Independent re-parse of both dex files.  changed_text: {old_text: new_text}.
    Returns a list of problems (empty = OK)."""
    O = Dex(old_data); N = Dex(new_data); b = N.b; errs = []
    if u32(b, 32) != len(b): errs.append('file_size')
    if hashlib.sha1(b[32:]).digest() != b[12:32]: errs.append('sha1')
    if zlib.adler32(b[12:]) & 0xffffffff != u32(b, 8): errs.append('adler32')
    if u32(b, 104) + u32(b, 108) != len(b): errs.append('data_size')
    st = N.strs
    for i in range(1, len(st)):
        if not KEY(st[i-1]) < KEY(st[i]): errs.append('string order at %d' % i); break
    q = N.secs[0x2002][1]
    for off in sorted(N.sdoff):
        if off != q: errs.append('string_data not contiguous'); break
        ln, q2 = uleb(b, off); q = b.index(b'\0', q2) + 1
    ti = [u32(b, N.toff + 4*i) for i in range(N.tsz)]
    if ti != sorted(ti): errs.append('type_ids order')
    mk = [(u16(b, N.moff+8*i), u32(b, N.moff+8*i+4), u16(b, N.moff+8*i+2)) for i in range(N.msz)]
    if mk != sorted(mk): errs.append('method_ids order')
    fk = [(u16(b, N.foff+8*i), u32(b, N.foff+8*i+4), u16(b, N.foff+8*i+2)) for i in range(N.fsz)]
    if fk != sorted(fk): errs.append('field_ids order')
    for i in range(N.tsz):
        if N.type_name(i) != O.type_name(i): errs.append('type name'); break
    for i in range(N.msz):
        if N.method(i) != O.method(i): errs.append('method id'); break
    oc = {(c, mid): co for c, m, mid, co in O.methods_code()}
    nc = {(c, mid): co for c, m, mid, co in N.methods_code()}
    if set(oc) != set(nc): errs.append('method set differs'); return errs
    mp = lambda s: changed_text.get(s, s)
    for k, a in oc.items():
        c2 = nc[k]
        if bool(a) != bool(c2): errs.append('code presence'); continue
        if not a: continue
        ua, ub = u32(O.b, a + 12), u32(b, c2 + 12)
        if ua != ub or code_item_len(O.b, a) != code_item_len(b, c2): errs.append('code size'); continue
        if O.b[a:a+8] != b[c2:c2+8]: errs.append('code header')
        for (p, op, sz), (q2, op2, sz2) in zip(iter_insns(O.b, a+16, ua), iter_insns(b, c2+16, ub)):
            if (op, sz) != (op2, sz2): errs.append('insn mismatch'); break
            if op in (0x1a, 0x1b):
                sa = O.strs[u16(O.b, p+2) if op == 0x1a else u32(O.b, p+2)]
                sb = N.strs[u16(b, q2+2) if op == 0x1a else u32(b, q2+2)]
                if mp(sa) != sb: errs.append('const-string %r -> %r' % (sa[:30], sb[:30]))
            elif O.b[p:p+sz*2] != b[q2:q2+sz*2]: errs.append('insn bytes differ'); break
        # try/catch + handlers identical
        tail_a = O.b[a + 16 + ua*2: a + code_item_len(O.b, a)]; tail_b = b[c2 + 16 + ub*2: c2 + code_item_len(b, c2)]
        if tail_a != tail_b: errs.append('try/handlers differ')
    return errs
