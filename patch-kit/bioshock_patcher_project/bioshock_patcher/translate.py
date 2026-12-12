"""Translation table loading + safety filtering."""
import json, os, re
from .dexio import Dex, select_changes
from .safety import risky_strings, looks_like_identifier, format_spec_signature, protected_indices

def load_config(path):
    cfg = json.load(open(path, encoding='utf-8'))
    cfg['_dir'] = os.path.dirname(os.path.dirname(os.path.abspath(path)))   # project root (config lives in data/)
    return cfg

def load_translations(cfg, extra_files=None):
    """First file wins on duplicate keys."""
    files = list(cfg['translation_files']) + list(extra_files or [])
    table = {}; src = {}
    for f in files:
        p = f if os.path.isabs(f) else os.path.join(cfg['_dir'], f)
        for k, v in json.load(open(p, encoding='utf-8')).items():
            if k not in table: table[k] = v; src[k] = os.path.basename(p)
    return table, src

def validate_pair(en, pt):
    """Return None if the pair is structurally safe, else a reason string."""
    if format_spec_signature(en) != format_spec_signature(pt): return 'format specifiers differ'
    if en.count('\n') != pt.count('\n'): return 'newline count differs'
    if (en[:1] == ' ') != (pt[:1] == ' ') or (en[-1:] == ' ') != (pt[-1:] == ' '): return 'edge spaces differ'
    if en.count('"') != pt.count('"') or en.count('(') != pt.count('(') or en.count(')') != pt.count(')'):
        return 'quotes/parentheses differ'
    return None

def filter_table(table, cfg, dex_blobs, log=print):
    """Apply never_translate, identifier guard, structure checks and the bytecode safety scan.
    dex_blobs: list of dex bytes. Returns (usable_table, skipped{reason:[keys]})."""
    never = set(cfg.get('never_translate', [])); allow = set(cfg.get('allow_translate', []))
    skipped = {}
    def skip(k, why): skipped.setdefault(why, []).append(k)
    cand = {}
    for k, v in table.items():
        if k in never: skip(k, 'never_translate list'); continue
        if looks_like_identifier(k) and k not in allow: skip(k, 'looks like an identifier/key'); continue
        bad = None if k in set(cfg.get('allow_structure_mismatch', [])) else validate_pair(k, v)
        if bad: skip(k, bad); continue
        cand[k] = v
    risky = {}
    for raw in dex_blobs:
        for k, why in risky_strings(raw, list(cand)).items(): risky.setdefault(k, []).extend(why)
    for k in list(cand):
        if k in risky and k not in allow:
            skip(k, 'used by code logic (%s)' % risky[k][0]); cand.pop(k)
    return cand, skipped

UI_HINT = re.compile(r'[A-Za-z]{3}')
def protect_filter(table, cfg, raw):
    """Per-dex: drop keys whose string is an identifier or is shared with non-launcher code."""
    D = Dex(raw); prot = protected_indices(raw, cfg.get('launcher_class_prefix', 'Lcom/bioshockport/'))
    allow = set(cfg.get('allow_translate', [])); keep = {}; dropped = {}
    idx = {s: i for i, s in enumerate(D.strs)}
    for k, v in table.items():
        i = idx.get(k)
        if i is not None and i in prot and k not in allow: dropped[k] = prot[i]
        else: keep[k] = v
    return keep, dropped

def untranslated_candidates(dex_blobs, table, cfg, extra_strings=None):
    """Find untranslated UI-like strings in launcher DEX and supplied resource pools.

    extra_strings is an iterable of (string, source_label) pairs, e.g. resources.arsc
    and compiled res/*.xml. Logic-linked and non-launcher-shared strings are marked
    risky and are never sent to automatic translation.
    """
    out = {}
    prefix = cfg.get('launcher_class_prefix', 'Lcom/bioshockport/')
    protected_texts = {}
    for raw in dex_blobs:
        D = Dex(raw)
        prot = protected_indices(raw, prefix)
        for idx, reason in prot.items():
            if idx < len(D.strs):
                protected_texts.setdefault(D.strs[idx], set()).add(reason)
        for c, m, mid, co in D.methods_code():
            if not co or not c.startswith(prefix):
                continue
            for p, op, i in D.const_strings(co):
                text = D.strs[i]
                if text in table or not UI_HINT.search(text) or looks_like_identifier(text):
                    continue
                out.setdefault(text, set()).add(m)

    for text, source in (extra_strings or []):
        if text in table or not UI_HINT.search(text) or looks_like_identifier(text):
            continue
        if len(text) > 500:
            continue
        out.setdefault(text, set()).add(source)

    risky = {}
    never = set(cfg.get('never_translate', []))
    for key in out:
        if key in never:
            risky.setdefault(key, set()).add('never_translate list')
        if looks_like_identifier(key):
            risky.setdefault(key, set()).add('identifier/path guard')
    for raw in dex_blobs:
        for key, reasons in risky_strings(raw, list(out)).items():
            risky.setdefault(key, set()).update(reasons)
    for key, reasons in protected_texts.items():
        if key in out:
            risky.setdefault(key, set()).update(reasons)

    return {
        key: {
            'methods': sorted(methods)[:6],
            'risky': sorted(risky.get(key, set()))
        }
        for key, methods in out.items()
    }
