"""Safety scan: find string constants whose value is *used by logic* (compared, stored as a
preference key, used as file name / URI / class name / log tag).  Translating those could change
game or launcher behaviour, so they are never translated automatically."""
import re
from .dexio import Dex, iter_insns, INVOKES, u16, u32

STRING_SINKS = {'equals','equalsIgnoreCase','startsWith','endsWith','contains','hashCode','compareTo',
                'compareToIgnoreCase','indexOf','lastIndexOf','matches','split','contentEquals','regionMatches',
                'parseInt','parseLong','parseFloat','parseBoolean','intern'}
CLASS_SINKS = {   # class substring -> any method counts
    'SharedPreferences': None, 'Landroid/os/Bundle;': None, 'Landroid/net/Uri;': None,
    'Ljava/io/File;': None, 'Ljava/lang/Class;': None, 'Landroid/util/Log;': None,
    'Ljava/util/HashMap;': {'get','containsKey','put','remove'}, 'Ljava/util/Map;': {'get','containsKey','put','remove'},
    'Landroid/content/Intent;': {'setAction','setType','setClassName','setPackage','getStringExtra','hasExtra'},
    'Landroid/content/ComponentName;': None, 'Ljava/lang/System;': {'getProperty','setProperty','getenv'},
    'Landroid/system/Os;': None, 'Landroid/os/Environment;': None,
}
IDENT = re.compile(r'^[A-Za-z0-9_.:/\\$@#%+\-=,;\[\]{}()<>*&|!?~^`\'"]*$')   # no spaces at all

def _invoke_args(b, p, op):
    w0 = u16(b, p); a = w0 >> 8
    if op in (0x74, 0x75, 0x76, 0x77, 0x78):
        c = u16(b, p + 4); return list(range(c, c + a))
    w2 = u16(b, p + 4); regs = [w2 & 0xf, (w2 >> 4) & 0xf, (w2 >> 8) & 0xf, (w2 >> 12) & 0xf, (a & 0xf)]
    return regs[:(a >> 4)]

def risky_strings(dex_bytes, keys, look=10):
    """Return {key_text: [reasons]} for strings in `keys` that are passed as an argument of a
    logic sink (register-tracked, so ternaries / display arrays are not flagged)."""
    D = Dex(dex_bytes); b = D.b; keyset = set(keys)
    rev = {i: s for i, s in enumerate(D.strs) if s in keyset}
    out = {}
    for c, m, mid, co in D.methods_code():
        if not co: continue
        ins = list(iter_insns(b, co + 16, u32(b, co + 12)))
        for n, (p, op, sz) in enumerate(ins):
            if op not in (0x1a, 0x1b): continue
            si = u16(b, p + 2) if op == 0x1a else u32(b, p + 2)
            if si not in rev: continue
            reg = u16(b, p) >> 8
            for q, o2, s2 in ins[n + 1:n + 1 + look]:
                if o2 in (0x1a, 0x1b) and (u16(b, q) >> 8) == reg: break      # register reused
                if o2 not in INVOKES: continue
                if reg not in _invoke_args(b, q, o2): continue
                cn, mn, _ = D.method(u16(b, q + 2)); why = None
                if cn == 'Ljava/lang/String;' and mn in STRING_SINKS: why = 'String.' + mn
                for k, allowed in CLASS_SINKS.items():
                    if k in cn and (allowed is None or mn in allowed): why = cn.split('/')[-1].rstrip(';') + '.' + mn
                if why: out.setdefault(rev[si], set()).add(why + ' @ ' + c.split('/')[-1].rstrip(';') + '.' + m)
                break
    return {k: sorted(v) for k, v in out.items()}

NON_UI_MARKERS = re.compile(
    r'(?i)(crash report|log\.txt|native crash|java crash|not recorded before|reason |'
    r'the app was updated|frozen by the system|stopped by|stopped it|something it depends on stopped|the app closed itself|closed by the user|ended by the system|destroyed by android|permission was changed|failed to start|not responding|no earlier run recorded|s ago, using|in the background|in front|'
    r'low memory|pss|rss|android\.intent\.|android\.permission\.|android\.settings\.|'
    r'\[input\]|input recording|iso-8859|yyyy-|mm/dd/yyyy|startcolor|endcolor|'
    r'keyboardhidden|screenlayout|smallestscreensize|layoutdirection|colormode|'
    r'grammaticalgender|fontweightadjustment|fontscale|insetleft|insetright|insettop|insetbottom|'
    r'catalog\.bdc|bulkcontent|shockgame\.u|== java error ==|== no log|^port: |^\s*\(api |^\s*\(64-bit\)|^\s*\(32-bit\)|^open $|, android $|screen made|settings changed since then|made anew by android|closed \(finishing|by android or the user|^thread |^app |^app \?|phone: |to the end \( |touches\)|was recorded from the save|this load is|it won.t follow the route|# length |touches over|from the next load|^no log$)'
)

NON_UI_EXTRA = re.compile(r'(?i)(times in this app; the last one|, 64-bit$|, 32-bit$|to the end \()')

def looks_like_identifier(s):
    """Conservative guard for code tokens, device IDs, key names and diagnostics."""
    if not isinstance(s, str) or not s:
        return True
    if NON_UI_MARKERS.search(s) or NON_UI_EXTRA.search(s):
        return True
    if any(ch in s for ch in ('<', '>', '|', '\\', '{', '}', '[', ']')) or '/' in s or '_' in s:
        return True
    if s.endswith(('.png', '.json', '.txt', '.ini', '.zip', '.xml', '.bdc', '.u')):
        return True
    if not re.search(r'\s', s):
        if re.match(r'^[a-z0-9_.:/\\$\-#@%]+$', s): return True
        if re.search(r'[a-z][A-Z]', s): return True
        if re.search(r'\d', s): return True
        if s.isupper() and len(s) > 1: return True
    return False

def format_spec_signature(s):
    return re.findall(r'%(?:\d+\$)?[-#+0(]*\d*(?:\.\d+)?[sdfxXcnb%]', s)

def protected_indices(dex_bytes, launcher_prefix):
    """String indices that must never be rewritten in this dex:
       - used as a type descriptor, field/method name, shorty or source-file name (identifiers)
       - loaded by const-string from a class OUTSIDE the launcher package (library / framework code)
    Returns {index: reason}."""
    from .dexio import u32
    D = Dex(dex_bytes); b = D.b; prot = {}
    for i in range(D.tsz): prot.setdefault(u32(b, D.toff + 4 * i), 'type descriptor')
    for i in range(D.psz): prot.setdefault(u32(b, D.poff + 12 * i), 'proto shorty')
    for i in range(D.fsz): prot.setdefault(u32(b, D.foff + 8 * i + 4), 'field name')
    for i in range(D.msz): prot.setdefault(u32(b, D.moff + 8 * i + 4), 'method name')
    for i in range(D.csz):
        v = u32(b, D.coff + 32 * i + 16)
        if v != 0xffffffff: prot.setdefault(v, 'source file')
    for c, m, mid, co in D.methods_code():
        if co and not c.startswith(launcher_prefix):
            for p, op, si in D.const_strings(co): prot.setdefault(si, 'also used by non-launcher code (%s)' % c.split('/')[-1].rstrip(';'))
    return prot
