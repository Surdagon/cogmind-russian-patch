"""Phase32: translate Garrison Access record texts in particles pool.
f1: marker '?' (prefix 4, seed=len-4=584, skip C=4, Cbyte=8, next_q JSF)
f2: marker 'x' (prefix 3, seed=3 brute-forced, Cbyte=22, next_x)
Encode: cipher = plain - randint(1,C) (mod 256); plain via CM-RU1.
Same total length; prefix bytes unchanged.
"""
import os, pathlib, gzip, hashlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import glyphs_ru as G

GAME = pathlib.Path(os.environ['COGMIND_DIR'])
SRC = pathlib.Path(__file__).resolve().parent.parent
BACKUP = pathlib.Path(os.environ['COGMIND_BACKUP'])
WORK = pathlib.Path(os.environ['COGMIND_WORK'])
LAB = SRC
PART = GAME / 'data' / 'particles.bin'

M = 0xFFFFFFFF

def rol(v, k):
    return ((v << k) | (v >> (32 - k))) & M

class Lemire:
    def __init__(self, nextfn):
        self.nextfn = nextfn
    def randint(self, lo, hi):
        limit = hi
        while True:
            r = self.nextfn()
            m = r * limit
            l = m & M
            if l >= limit:
                return lo + (m >> 32)
            t = ((1 << 32) - limit) % limit
            if l >= t:
                return lo + (m >> 32)

def make_next_x(seed):
    st = [seed & M, seed & M, (seed + 1) & M]
    def nxt():
        b = st[1]
        t = (b * 0x9E3779BB) & M
        c1 = (st[2] ^ b) & M
        st[2] = c1
        st[1] = (rol(b, 26) ^ c1 ^ ((c1 << 9) & M)) & M
        st[2] = rol(c1, 13)
        return t
    return nxt

def make_next_q(seed):
    st = [seed & M, (seed + 1) & M, (seed + 2) & M]
    def nxt():
        st[0] = (st[0] + 0x423A35C7) & M
        s0 = st[0]
        t = (rol(st[1], 21) ^ s0) & M
        st[1] = (rol(st[2], 13) + t) & M
        st[2] = (s0 + t) & M
        return st[2]
    return nxt

def rseq(kind, seed, cbyte, n, skip_c=None):
    mk = make_next_x if kind == 'x' else make_next_q
    lg = Lemire(mk(seed & M))
    if skip_c:
        v = lg.randint(1, skip_c)
        for _ in range(v):
            lg.randint(1, skip_c)
    return [lg.randint(1, cbyte) for _ in range(n)]

def decode_body(kind, body, seed, cbyte, skip_c=None):
    rs = rseq(kind, seed, cbyte, len(body), skip_c)
    return bytes((c + r) & 0xFF for c, r in zip(body, rs))

def encode_body(kind, plain_bytes, seed, cbyte, skip_c=None):
    rs = rseq(kind, seed, cbyte, len(plain_bytes), skip_c)
    return bytes((p - r) & 0xFF for p, r in zip(plain_bytes, rs))

RU1 = ('Тяжелые дверные проемы - входы и выходы из [Гарнизон] коридорных сетей. '
       'Для безопасного прохода отрядов реагирования в потенциальную зону огня '
       'сама установка укреплена против взрывчатки и кинетического оружия, '
       'иначе будет чрезмерный сопутствующий ущерб. Соответствующие защитные '
       'меры сделали ее несколько уязвимой к тепловым атакам. В экстренных '
       'ситуациях, когда район захвачен, или в гарнизон проникли, вход и '
       'внутренний тоннель могут быть навсегда запечатаны, чтобы пресечь '
       'проход и сдержать угрозу.')
RU2 = RU1.replace('[Гарнизон]', 'Гарнизон')

ENTRIES = [
    # off, total_len, kind, prefix_len, seed, cbyte, skip_c, ru, en_prefix
    (13181718, 588, 'q', 4, 584, 8, 4, RU1, b'&?h0'),
    (13182310, 585, 'x', 3, 3, 22, None, RU2, None),  # prefix checked separately
]

data = bytearray(gzip.decompress(PART.read_bytes()))
print('particles decompressed len', len(data))

for off, total, kind, plen, seed, cbyte, skip_c, ru, en_prefix in ENTRIES:
    field = bytes(data[off:off+total])
    assert len(field) == total, (off, len(field))
    if en_prefix:
        assert field[:plen] == en_prefix, (off, field[:plen])
    body = field[plen:]
    # sanity: decode current EN (for f2 seedbyte is field[2], prefix kept)
    en_plain = decode_body(kind, body, seed, cbyte, skip_c)
    print(f'off {off} kind {kind} en_plain[:50]={en_plain[:50]!r}')
    enc = G.encode(ru)
    assert len(enc) <= len(body), (off, len(enc), len(body))
    padded = enc + b' ' * (len(body) - len(enc))
    new_body = encode_body(kind, padded, seed, cbyte, skip_c)
    # round-trip check
    back = decode_body(kind, new_body, seed, cbyte, skip_c)
    assert back == padded, (off, back[:60], padded[:60])
    data[off+plen:off+total] = new_body
    print(f'patched @{off} ru_len={len(enc)} body_len={len(body)}')

gz = gzip.compress(bytes(data), compresslevel=9, mtime=0)
PART.write_bytes(gz)
(WORK / 'particles_ru_probe43.bin').write_bytes(gz)
assert len(gzip.decompress(gz)) == len(data)
print('particles installed, sha256', hashlib.sha256(gz).hexdigest().upper()[:16], 'len', len(gz))
