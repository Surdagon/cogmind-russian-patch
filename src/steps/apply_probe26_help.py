"""Phase7: ESC help screen literals on probe25 exe (same-length CM-RU1).
Help cluster @8365292-8366620, HUD legend @8369744+, restore/hibernate
buttons, help tabs/commands cluster @8463xxx. All asserted.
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
    print(f'{label} @{off}: {old!r} -> {ru!r}')

P = [
    # help cluster (mouse help, left column + panel helps)
    (8365292, b'Left-click', 'ЛЕВ.КЛИК', 'hLeft'),
    (8365304, b' - On enemy to target and fire', ' - В врага: цель и огонь', 'hEnemy'),
    (8365336, b' - On self to pick up item', ' - В себя: поднять предмет', 'hSelfPick'),
    (8365364, b' - On position to move', ' - В позицию: идти', 'hPosMove'),
    (8365388, b'Right-click', 'ПРАВ.КЛИК', 'hRight'),
    (8365400, b' - On self, robot, item, or machine for info', ' - В себя/робота/предмет/машину: инфо', 'hInfo'),
    (8365448, b' - Out of sight to pan map (or hold shift and move cursor)', ' - Вне вида: двигать карту (Shift+курсор)', 'hPan'),
    (8365508, b' - Hold to set view centerpoint (maintained on move)', ' - Держать: центр вида (сохраняется)', 'hCenter'),
    (8365564, b' - To close/cancel', ' - Закрыть/отмена', 'hClose'),
    (8365584, b'Scroll wheel with Shift to zoom', 'Колесо+SHIFT: масштаб', 'hZoom'),
    (8365616, b'Shift-right-click on ally to issue order', 'SHIFT+ПКМ по союзнику: приказ', 'hOrder'),
    (8365660, b'Scroll wheel to wait', 'Колесо: ждать', 'hWait'),
    (8365684, b'Enter to center on self', 'ENTER: центрир. себя', 'hCenterSelf'),
    (8365708, b'Escape / ? / F1 for help/options', 'ESC / ? / F1: помощь/опции', 'hEsc'),
    (8365744, b'Click to expand/shrink', 'Клик: раскрыть/сжать', 'hExpand'),
    (8365768, b'Scroll wheel to scroll', 'Колесо: прокрутка', 'hScroll1'),
    (8365792, b'Left-click to order', 'ЛКМ: приказ', 'hOrder2'),
    (8365812, b'Right-click for info', 'ПКМ: инфо', 'hInfo1'),
    (8365836, b'Scroll wheel to scroll', 'Колесо: прокрутка', 'hScroll2'),
    (8365860, b'Hover over [ALL] to show pending orders', 'Наведи на [ALL]: приказы', 'hHoverAll'),
    (8365900, b'Change console: F5~F8', 'Смена консоли: F5~F8', 'hConsole1'),
    (8365924, b'Left-click to toggle intel', 'ЛКМ: перекл. инфо', 'hIntel'),
    (8365952, b'Scroll wheel to scroll', 'Колесо: прокрутка', 'hScroll3'),
    (8365976, b'Change console: F5~F8', 'Смена консоли: F5~F8', 'hConsole2'),
    (8366000, b'Scroll wheel to scroll', 'Колесо: прокрутка', 'hScroll4'),
    (8366024, b'(auto-scrolls with log)', '(автопишет с логом)', 'hAuto'),
    (8366048, b'Scroll wheel to scroll', 'Колесо: прокрутка', 'hScroll5'),
    (8366072, b'Left-click to activate/deactivate', 'ЛКМ: вкл/выкл', 'hActivate'),
    (8366108, b'Right-click for info', 'ПКМ: инфо', 'hInfo2'),
    (8366132, b'Drag & Drop', 'ПЕРЕНОС', 'hDrag1'),
    (8366144, b' - Between slots to reorganize parts', ' - Между слотами: пересорт. частей', 'hDragSlots'),
    (8366184, b' - To inventory to detach', ' - В инвентарь: снять', 'hDragInv'),
    (8366212, b' - To map to drop', ' - На карту: дроп', 'hDragMap1'),
    (8366232, b'Data Visualization', 'ВИЗ. ДАННЫХ', 'hDataViz'),
    (8366252, b' (c) Coverage: Relative coverage given current loadout', ' (c) Покрытие: относ. при тек. сборке', 'hCov'),
    (8366308, b' (e) Energy: Energy generation/consumption', ' (e) Энергия: генерация/расход', 'hEnergy'),
    (8366352, b' (w) Integrity: Remaining integrity (%)', ' (w) Целостность: остаток (%)', 'hIntegrity'),
    (8366392, b' (q) Info: Essential stat summary', ' (q) Инфо: сводка статов', 'hInfoStat'),
    (8366428, b'Left-click < INVENTORY > to open/close inventory, then:', 'ЛКМ < INVENTORY >: откр/закр. инвентарь, потом:', 'hInvOpen'),
    (8366484, b'Left-click to attach', 'ЛКМ: прикрепить', 'hAttach'),
    (8366508, b'Right-click for info', 'ПКМ: инфо', 'hInfo3'),
    (8366532, b'Scroll wheel to scroll', 'Колесо: прокрутка', 'hScroll6'),
    (8366556, b'Drag & Drop', 'ПЕРЕНОС', 'hDrag2'),
    (8366568, b' - To parts list to attach/swap', ' - В PARTS: крепить/менять', 'hDragParts'),
    (8366600, b' - To map to drop', ' - На карту: дроп', 'hDragMap2'),
    # HUD legend parentheticals
    (8369744, b' ( remaining core integrity )', ' ( остаток целостн. ядра )', 'legCore1'),
    (8369776, b' ( available energy )', ' ( дост. энергия )', 'legEnergy1'),
    (8369800, b' ( available matter )', ' ( дост. материя )', 'legMatter1'),
    (8369824, b' ( remaining core integrity )', ' ( остаток целостн. ядра )', 'legCore2'),
    (8369856, b' ( available energy )', ' ( дост. энергия )', 'legEnergy2'),
    (8369880, b' ( available matter )', ' ( дост. материя )', 'legMatter2'),
    (8369904, b' ( system corruption level )', ' ( уровень повреждения )', 'legCorr'),
    (8369936, b' ( temperature/heat level )', ' ( уровень температуры )', 'legTemp'),
    (8369964, b' ( movement type and speed )', ' ( тип движения и скорость )', 'legMove'),
    (8369996, b' ( time elapsed )', ' ( время прошло )', 'legTime'),
    (8370016, b' ( current location )', ' ( текущая позиция )', 'legLoc'),
    # restore/hibernate buttons
    (8167572, b'- CREATE RESTORE POINT -', '- СОЗДАТЬ ТОЧКУ -', 'btnCreate'),
    (8169204, b'- LOAD RESTORE POINT -', '- ЗАГРУЗИТЬ ТОЧКУ -', 'btnLoad'),
    (8171612, b'- HIBERNATE -', '- СПАТЬ -', 'btnHibernate'),
    (8166876, b'- ABORT -', '- АБОРТ -', 'btnAbort'),
    (8175320, b'- SHUTDOWN -', '- ВЫКЛ! -', 'btnShutdown'),
    (8171628, b'[Save]', '[Сейв]', 'btnSave'),
    (8170892, b'[Load]', '[Загр]', 'btnLoadSub'),
    (8172244, b'[Save & Quit]', '[Сейв+выход]', 'btnSaveQuit'),
    (8167316, b'[Quit, Delete Save]', '[Выход, уд. сейв]', 'btnQuitDel'),
    (8167556, b'[Self-destruct]', '[Самоуничт.]', 'btnSelfDest'),
    (8499920, b'(none)', '(нет)', 'none1'),
    (7923476, b'(none)', '(нет)', 'none2'),
    # keybind list extras
    (8367972, b'Help/Options', 'Помощь/Опции', 'kbHelp'),
    (8368008, b'Save & Quit', 'Сейв+выход', 'kbSaveQuit'),
    (8368048, b'Dump Current Stats', 'ДАМП СТАТОВ', 'kbDump'),
    (8368076, b'Self-Destruct/Restart', 'САМОУНИЧТ./РЕСТАРТ', 'kbSelfDest'),
    # NOTE: tabs/commands cluster @8463xxx intentionally NOT patched:
    # that table is searched by name (sorted lookup) - Cyrillic names
    # loop the title/commands screen init (verified by bisection).
    # Tab labels derive from CMD_COMMANDS_* ids and stay EN.
]
for off, old, ru, lbl in P:
    patch_at(off, old, ru, lbl)

print(f'patched {len(P)} literals')
EXE.write_bytes(bytes(data))
(WORK / 'COGMIND_probe26.exe').write_bytes(bytes(data))
print('hash', hashlib.sha256(bytes(data)).hexdigest().upper()[:12], 'installed')
