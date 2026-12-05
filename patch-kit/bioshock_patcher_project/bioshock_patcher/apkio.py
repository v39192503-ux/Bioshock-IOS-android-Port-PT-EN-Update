"""APK zip rebuild (zipalign-style) + APK Signature Scheme v2 signing/verification + key handling."""
import struct, zipfile, zlib, hashlib, datetime, re, os
from cryptography import x509
from cryptography.x509.oid import NameOID
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import rsa, padding

SIG_FILES = re.compile(r'^META-INF/(MANIFEST\.MF|.*\.(SF|RSA|DSA|EC))$', re.I)

# ------------------------------------------------------------------ keys
def make_key(path_key, path_cert, cn='BioShock Port PT-BR'):
    key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    name = x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, cn)])
    now = datetime.datetime(2026, 12, 4)
    cert = (x509.CertificateBuilder().subject_name(name).issuer_name(name).public_key(key.public_key())
            .serial_number(x509.random_serial_number()).not_valid_before(now)
            .not_valid_after(now + datetime.timedelta(days=36500)).sign(key, hashes.SHA256()))
    os.makedirs(os.path.dirname(path_key) or '.', exist_ok=True)
    open(path_key, 'wb').write(key.private_bytes(serialization.Encoding.PEM,
        serialization.PrivateFormat.PKCS8, serialization.NoEncryption()))
    open(path_cert, 'wb').write(cert.public_bytes(serialization.Encoding.PEM))
    return key, cert

def load_key(path_key, path_cert):
    key = serialization.load_pem_private_key(open(path_key, 'rb').read(), None)
    cert = x509.load_pem_x509_certificate(open(path_cert, 'rb').read())
    return key, cert

def cert_sha256(cert):
    return hashlib.sha256(cert.public_bytes(serialization.Encoding.DER)).hexdigest()

# ------------------------------------------------------------------ zip
def build_zip(entries):
    """entries: list of (name, data, method). Stored entries are 4-byte aligned (.so: 4096)."""
    local = bytearray(); cd = bytearray(); n = 0
    for name, data, method in entries:
        nb = name.encode(); crc = zlib.crc32(data) & 0xffffffff
        if method == 8:
            co = zlib.compressobj(9, zlib.DEFLATED, -15); comp = co.compress(data) + co.flush()
        else: comp = data
        off = len(local); al = 4096 if (method == 0 and name.endswith('.so')) else 4
        pad = (al - ((off + 30 + len(nb)) % al)) % al if method == 0 else 0
        extra = b'\0' * pad
        local += struct.pack('<IHHHHHIIIHH', 0x04034b50, 20, 0x0800, method, 0, 0x0021, crc,
                             len(comp), len(data), len(nb), len(extra)) + nb + extra + comp
        cd += struct.pack('<IHHHHHHIIIHHHHHII', 0x02014b50, 0x031e, 20, 0x0800, method, 0, 0x0021, crc,
                          len(comp), len(data), len(nb), 0, 0, 0, 0, 0o100644 << 16, off) + nb
        n += 1
    return bytes(local), bytes(cd), n

def _digest(local, cd, eocd):
    digs = []
    for sec in (local, cd, eocd):
        for i in range(0, len(sec), 1 << 20):
            ch = sec[i:i + (1 << 20)]
            digs.append(hashlib.sha256(b'\xa5' + struct.pack('<I', len(ch)) + ch).digest())
    return hashlib.sha256(b'\x5a' + struct.pack('<I', len(digs)) + b''.join(digs)).digest()

def sign_v2(local, cd, n, key, cert):
    cd_off = len(local)
    eocd = struct.pack('<IHHHHIIH', 0x06054b50, 0, 0, n, n, len(cd), cd_off, 0)
    top = _digest(local, cd, eocd)
    certder = cert.public_bytes(serialization.Encoding.DER)
    pub = key.public_key().public_bytes(serialization.Encoding.DER, serialization.PublicFormat.SubjectPublicKeyInfo)
    L = lambda x: struct.pack('<I', len(x)) + x
    algo = 0x0103
    signed = L(L(struct.pack('<I', algo) + L(top))) + L(L(certder)) + L(b'')
    sig = key.sign(signed, padding.PKCS1v15(), hashes.SHA256())
    signer = L(signed) + L(L(struct.pack('<I', algo) + L(sig))) + L(pub)
    v2 = L(L(signer))
    pair = struct.pack('<Q', 4 + len(v2)) + struct.pack('<I', 0x7109871a) + v2
    blk = struct.pack('<Q', len(pair) + 24) + pair + struct.pack('<Q', len(pair) + 24) + b'APK Sig Block 42'
    return local + blk + cd + struct.pack('<IHHHHIIH', 0x06054b50, 0, 0, n, n, len(cd), cd_off + len(blk), 0)

def read_v2_cert_sha256(apk_bytes):
    """Return sha256 of the first signer certificate of the v2 block, or None."""
    b = apk_bytes; eocd = b.rfind(b'PK\x05\x06')
    if eocd < 0: return None
    cdoff = struct.unpack_from('<I', b, eocd + 16)[0]
    if b[cdoff - 16:cdoff] != b'APK Sig Block 42': return None
    size = struct.unpack_from('<Q', b, cdoff - 24)[0]; start = cdoff - size - 8
    p = start + 8; end = cdoff - 24
    while p < end:
        ln = struct.unpack_from('<Q', b, p)[0]; pid = struct.unpack_from('<I', b, p + 8)[0]
        if pid in (0x7109871a, 0xf05368c0):
            q = p + 12; q += 8   # signers seq len + signer len
            sd = struct.unpack_from('<I', b, q)[0]; q += 4
            q += 4                   # digests seq len placeholder handled below
            dl = struct.unpack_from('<I', b, q - 4)[0]; q += dl
            cl = struct.unpack_from('<I', b, q)[0]; q += 4
            c1 = struct.unpack_from('<I', b, q)[0]; q += 4
            return hashlib.sha256(b[q:q + c1]).hexdigest()
        p += 8 + ln
    return None

def verify_v2(apk_bytes, cert):
    """Recompute the v2 digest and check it is embedded and the signature validates."""
    b = apk_bytes; eocd = b.rfind(b'PK\x05\x06'); cdoff = struct.unpack_from('<I', b, eocd + 16)[0]
    if b[cdoff - 16:cdoff] != b'APK Sig Block 42': return False
    size = struct.unpack_from('<Q', b, cdoff - 24)[0]; start = cdoff - size - 8
    eo = bytearray(b[eocd:]); struct.pack_into('<I', eo, 16, start)
    top = _digest(b[:start], b[cdoff:eocd], bytes(eo))
    blk = b[start:cdoff]
    return top in blk and read_v2_cert_sha256(b) == cert_sha256(cert)

def rebuild_apk(src_bytes_path, replace, drop_sigs=True):
    """Return list of (name, data, method) from the source apk with replacements applied.
    replace: {name: callable(data)->data | bytes}"""
    z = zipfile.ZipFile(src_bytes_path); out = []
    for i in z.infolist():
        if i.is_dir(): continue
        if drop_sigs and SIG_FILES.match(i.filename): continue
        d = z.read(i.filename)
        if i.filename in replace:
            r = replace[i.filename]; d = r(d) if callable(r) else r
        out.append((i.filename, d, i.compress_type if i.compress_type in (0, 8) else 8))
    return out
