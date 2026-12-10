"""Phase30: hacking left-panel display labels in the derelict-system
cluster @8443268-8443796 (display copies paired with lowercase keys,
keys untouched), plus SKIM network/key lines.
Runs on phase29 exe (after probe41).
"""
import os, pathlib, hashlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import glyphs_ru as G

GAME = pathlib.Path(os.environ['COGMIND_DIR'])
SRC = pathlib.Path(__file__).resolve().parent.parent
BACKUP = pathlib.Path(os.environ['COGMIND_BACKUP'])
WORK = pathlib.Path(os.environ['COGMIND_WORK'])
LAB = SRC
EXE = GAME / 'COGMIND.exe'
data = bytearray(EXE.read_bytes())
print('base hash', hashlib.sha256(bytes(data)).hexdigest().upper()[:12])

def patch_at(off, old, ru, label):
    if isinstance(old, str):
        old = old.encode('ascii')
    enc = G.encode(ru)
    assert len(enc) <= len(old), (label, ru, len(enc), len(old))
    assert bytes(data[off:off+len(old)]) == old, (label, off, bytes(data[off:off+len(old)]))
    data[off:off+len(old)] = enc + b' ' * (len(old) - len(enc))
    print(f'{label} @{off}')

P = [
    (8443268, b' ACTIVE ', ' АКТИВ. ', 'badgeActive1'),
    (8443280, b' ACTIVE ', ' АКТИВ. ', 'badgeActive2'),
    (8443336, b' INACTIVE ', ' НЕАКТ. ', 'badgeInactive1'),
    (8443348, b' INACTIVE ', ' НЕАКТ. ', 'badgeInactive2'),
    (8443416, b'Authchips (Active)', 'Чипы (активны)', 'authchipsActive'),
    (8443484, b'Authchips (Inactive)', 'Чипы (неактивны)', 'authchipsInactive'),
    (8443560, b'System', 'СИСТ.', 'hackSystemMain'),
    (8443584, b' (Limited)', ' (Огран.)', 'hackLimited'),
    (8443620, b'Status', 'СТАТУС', 'hackStatusMain'),
    (8443652, b'Node:', 'Узел:', 'hackNode'),
    (8443672, b'Linking terminal botnet (', 'Линкую ботнет терминала (', 'hackLinkBotnet'),
    (8443708, b'Linking operator network (', 'Линкую сеть оператора (', 'hackLinkOperator'),
    (8443736, b'Applying dynamic key...', 'Применяю ключ...', 'hackDynKey'),
    (8443760, b'Applying dynamic key... expired', 'Применение ключа истекло', 'hackDynKeyExpired'),
]
for off, old, ru, lbl in P:
    patch_at(off, old, ru, lbl)

print(f'hack left-panel patches done: {len(P)}')
EXE.write_bytes(bytes(data))
(WORK / 'COGMIND_probe42.exe').write_bytes(bytes(data))
print('hash', hashlib.sha256(bytes(data)).hexdigest().upper()[:12], 'installed')
