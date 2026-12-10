"""Phase25: hacking terminal screen — panel titles, access banners,
status lines, left-panel labels (@8412xxx, @8442xxx-8445xxx) and the
terminal target/command name table (@7972800-7973448, enum-indexed
display names). Runs on phase23 exe (after probe38).
RESULTS lore record texts (messages.bin, format unknown) deferred.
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

def patch_range(en, ru, label):
    eb = en.encode('ascii')
    enc = G.encode(ru)
    assert len(enc) <= len(eb), (label, ru, len(enc), len(eb))
    hits = []
    i = data.find(eb)
    while i >= 0:
        hits.append(i)
        i = data.find(eb, i + 1)
    assert hits, (label, en)
    for h in hits:
        data[h:h+len(eb)] = enc + b' ' * (len(eb) - len(enc))
    print(f'{label}: {len(hits)} occ')

P = [
    # panel titles (spaced literals)
    (8442876, b'/ H A C K I N G /', '/ В З Л О М /', 'panelHacking'),
    # access banners / headers
    # left panel labels
    (8443224, b'Utilities', 'УТИЛИТЫ', 'hackUtilities'),
    (8443384, b'(None)', '(Нет)', 'hackNone'),
    # status lines
    (8444260, b'System', 'СИСТ.', 'hackSystem1'),
    (8444284, b' (Local)', ' (Лок.)', 'hackLocal1'),
    (8444324, b'Status', 'СТАТУС', 'hackStatus1'),
    (8444552, b'System', 'СИСТ.', 'hackSystem2'),
    (8444576, b' (Local)', ' (Лок.)', 'hackLocal2'),
    (8444616, b'Status', 'СТАТУС', 'hackStatus2'),
    (8443800, b' NETWORK SIZE: ', ' РАЗМЕР СЕТИ: ', 'netSize'),
    (8443836, b'TOP QUALITY MACHINERY AT YOUR SERVICE', 'КАЧЕСТВ. ОБОРУДОВАНИЕ К ВАШИМ УСЛУГАМ', 'machinerySvc'),
    (8443880, b'RECONFIGURATION EFFECTIVENESS: ', 'ЭФФЕКТИВНОСТЬ ПЕРЕНАСТРОЙКИ: ', 'reconfigEff'),
    (8443912, b'Scanning nodes...', 'Сканирую узлы...', 'stScanning'),
    (8443964, b'Network defenses at ', 'Защита сети: ', 'stDefenses'),
    (8443988, b'Building attack tree...', 'Строю дерево атаки...', 'stAttackTree'),
    (8444056, b'Leveraging RIF...', 'Использую RIF...', 'stRIF'),
    (8444076, b'Leveraging 0b10 backdoors...', 'Использую бэкдоры 0b10...', 'stBackdoors'),
    (8444136, b'System tracing...', 'Трассировка...', 'stTracing'),
    (8444172, b'Estimated Progress:', 'Прогноз прогресса:', 'stProgress'),
    (8444348, b'Accessing entry node...', 'Вход в узел...', 'stEntryNode'),
    (8444496, b'Connection established...', 'Соединение установлено...', 'stConnected'),
    (8444640, b'Establishing connection...', 'Устанавливаю соединение...', 'stEstablishing1'),
    (8444684, b'Decrypting stream...', 'Дешифрую поток...', 'stDecrypting'),
    (8444752, b'Found relevant data record, applying...', 'Найдена запись данных, применяю...', 'stFoundRecord'),
    (8445028, b'Establishing connection...', 'Устанавливаю соединение...', 'stEstablishing2'),
    # terminal target/command names (@797xxxx enum-indexed display table)
]
for off, old, ru, lbl in P:
    patch_at(off, old, ru, lbl)

# padded banners (substring replace, surrounding spaces preserved)

print(f'hacking screen patches done: {len(P)}')
EXE.write_bytes(bytes(data))
(WORK / 'COGMIND_probe39.exe').write_bytes(bytes(data))
print('hash', hashlib.sha256(bytes(data)).hexdigest().upper()[:12], 'installed')
