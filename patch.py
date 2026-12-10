#!/usr/bin/env python3
"""Cogmind RU localization patcher.

Applies the Russian localization to a pristine Cogmind installation
in-place (exe binary patches + data file patches + repainted font
sheets). Original files are backed up on first run, so the patch is
fully reversible with --restore. No game files are distributed with
this repository — everything is generated from your own game copy.

Verified game version: Cogmind Beta 17.1 (build 260906a), x86 EXE
SHA256 6D24C525C12DE38F3FC21017B023F22EA6D3EC94E3B160D83EF0570327701666.

Usage:
  python patch.py --game "G:\\SteamLibrary\\steamapps\\common\\Cogmind"
  python patch.py --check
  python patch.py --restore

Requires Python 3.10+ and: pip install pillow pefile
"""
import argparse, hashlib, os, pathlib, shutil, subprocess, sys

REPO = pathlib.Path(getattr(sys, '_MEIPASS', pathlib.Path(__file__).resolve().parent))
SRC = REPO / 'src'
STEPS_DIR = SRC / 'steps'

PRISTINE_EXE_HASH = '6D24C525C12DE38F3FC21017B023F22EA6D3EC94E3B160D83EF0570327701666'
PATCHED_EXE_HASH = 'FA59395B41A374E7AA4209AE01F10FE04D2950CDB0B0603FC8CA406BDCCA8061'

# backup filename (flat, in <game>/cogmind-ru-backup/originals/) -> path in game dir
FILES = [
    ('COGMIND.exe', 'COGMIND.exe'),
    ('cogmind.x', 'cogmind.x'),
    ('manual.txt', 'manual.txt'),
    ('item.bin', 'data/item.bin'),
    ('particles.bin', 'data/particles.bin'),
    ('entity.bin', 'data/entity.bin'),
    ('dialogue1.bin', 'data/dialogue1.bin'),
    ('dialogue2.bin', 'data/dialogue2.bin'),
    ('dialogue3.bin', 'data/dialogue3.bin'),
    ('dialogue4.bin', 'data/dialogue4.bin'),
    ('dialogue5.bin', 'data/dialogue5.bin'),
    ('dialogue6.bin', 'data/dialogue6.bin'),
    ('_config.xt', 'data/fonts/_config.xt'),
    ('system.cfg', 'user/system.cfg'),
    ('options.cfg', 'user/options.cfg'),
]

EXPECTED_AFTER_PATCH = {
    'COGMIND.exe': 'fa59395b41a374e7aa4209ae01f10fe04d2950cdb0b0603fc8ca406bdcca8061',
    'cogmind.x': 'e3a246e7c0b9cf1fb42b2e1a2541977139b938454c5c4314eec60819b0abfac0',
    'manual.txt': 'ad2724257c2b4a646eef875bc0233e70aa042dc639092784cda6923ff9b8df0f',
    'data/item.bin': 'e6fc24bc00256b38517ddd0cda937e7c88cfda2a8dc7fcea281109ee1f0123ee',
    'data/particles.bin': 'fa831524f914fb9bcd84a0666e5484ab817b24f9f93ab5ed5fd68f62826581fe',
    'data/entity.bin': 'cdbc81ecec4f52dd27581c18dcfee736c582abb7d02383b1adab6892fe614fb1',
    'data/dialogue1.bin': '74134e0740d367a64c035bdb538e0e1441529165cef6aec66a4f4fd2c3941b04',
    'data/dialogue2.bin': 'e70c64a39ff62525748c24395bf7708bf29b9a909e0d635fee39ba75f0755864',
    'data/dialogue3.bin': '95da0656d0bcf06499b4985aafedfbdd975cc90d1bae729eac9c8ae6f6d86f0d',
    'data/dialogue4.bin': '39f28875c7541141955c84813666ec946eacd6cf75a6f2b921348171b02c4a94',
    'data/dialogue5.bin': '58f02a56da7e7fd3e5f0e66b903d81314e9b5dc9be80e1c9d0c025fee6194c1e',
    'data/dialogue6.bin': '888e19cb2112326653195c5c46ca572e231b713a89c1e0eb215ecdff5fe7bf53',
    'data/fonts/_config.xt': '5aae7912e3e1d39b9c6ffe5e0941e267525af01729293da269fc88147524439c',
}

STEPS = [
    'apply_probe19.py', 'apply_probe20_hud.py', 'apply_probe21_slots.py',
    'apply_probe22_hud2.py', 'apply_probe23_data.py', 'apply_probe24_hud3.py',
    'apply_probe25_data.py', 'apply_probe26_help.py', 'apply_probe28_help2.py',
    'apply_probe29_tooltips.py', 'apply_probe30_effects.py', 'apply_probe31_traits.py',
    'apply_probe32_status.py',
    'apply_probe35_statustips.py',
    'apply_probe36_alerts.py',
    'paint_all_fonts.py', 'patch_phase2.py', 'patch_entities.py',
    'patch_others.py', 'patch_descs.py', 'patch_messages.py',
    'patch_entitymodels.py', 'patch_effects.py', 'apply_probe33_misc.py',
    'apply_probe34_combatlog.py', 'restore_keys.py', 'apply_probe37_botverbs.py',
    'apply_probe38_entitytips.py', 'apply_probe39_hacking.py',
    'apply_probe40_hackpanel.py', 'apply_probe41_machinenames.py',
    'apply_probe42_hackleft.py', 'apply_probe43_garrison.py',
    'patch_dialogue.py',
]


def sha256(p):
    return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()


def find_game():
    env = os.environ.get('COGMIND_DIR')
    if env:
        return pathlib.Path(env)
    candidates = []
    try:
        import winreg
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r'Software\Valve\Steam') as k:
            steam_path, _ = winreg.QueryValueEx(k, 'SteamPath')
        candidates.append(pathlib.Path(steam_path))
        vdf = pathlib.Path(steam_path) / 'steamapps' / 'libraryfolders.vdf'
        if vdf.exists():
            import re
            for m in re.finditer(r'"path"\s+"([^"]+)"', vdf.read_text(encoding='utf-8', errors='replace')):
                candidates.append(pathlib.Path(m.group(1).replace('\\\\', '\\')))
    except Exception:
        pass
    for root in candidates:
        g = root / 'steamapps' / 'common' / 'Cogmind'
        if (g / 'COGMIND.exe').exists():
            return g
    return None


def game_running():
    if os.name != 'nt':
        return False
    try:
        out = subprocess.run(['tasklist', '/FI', 'IMAGENAME eq COGMIND.exe'],
                             capture_output=True, text=True, timeout=30).stdout
        return 'COGMIND.exe' in out
    except Exception:
        return False


def backup_dir(game):
    return game / 'cogmind-ru-backup' / 'originals'


def work_dir(game):
    return game / 'cogmind-ru-backup' / 'work'


def make_backup(game):
    bdir = backup_dir(game)
    if (bdir / 'COGMIND.exe').exists():
        return bdir
    bdir.mkdir(parents=True, exist_ok=True)
    for flat, rel in FILES:
        src = game / rel
        if src.exists():
            shutil.copyfile(src, bdir / flat)
    print(f'originals backed up to {bdir}')
    return bdir


def do_restore(game):
    bdir = backup_dir(game)
    if not (bdir / 'COGMIND.exe').exists():
        print(f'ERROR: no backup found at {bdir}. Nothing to restore.')
        return 1
    for flat, rel in FILES:
        src = bdir / flat
        if src.exists():
            shutil.copyfile(src, game / rel)
            print(f'restored {rel}')
    print('DONE: game files are pristine again. Saves untouched.')
    return 0


def do_check(game):
    exe = game / 'COGMIND.exe'
    if not exe.exists():
        print('ERROR: COGMIND.exe not found in', game)
        return 1
    h = sha256(exe).upper()
    if h == PRISTINE_EXE_HASH:
        print('status: PRISTINE (not patched)')
    elif h == PATCHED_EXE_HASH:
        print('status: PATCHED (RU localization)')
    else:
        print(f'status: UNKNOWN exe hash {h[:16]}... (different game version?)')
    allok = True
    for rel, exp in EXPECTED_AFTER_PATCH.items():
        p = game / rel
        if not p.exists():
            print(f'  MISSING {rel}')
            allok = False
        elif sha256(p) != exp:
            print(f'  DIFFERS from patched build: {rel}')
            allok = False
    if h == PATCHED_EXE_HASH and allok:
        print('all files match the expected patched build (deterministic)')
    return 0


def do_patch(game, force=False):
    exe = game / 'COGMIND.exe'
    if not exe.exists():
        print('ERROR: COGMIND.exe not found in', game)
        return 1
    if game_running():
        print('ERROR: Cogmind is running. Close the game first, then re-run.')
        return 1
    h = sha256(exe).upper()
    bdir = backup_dir(game)
    have_backup = (bdir / 'COGMIND.exe').exists()
    if h == PRISTINE_EXE_HASH:
        if not have_backup:
            make_backup(game)
    elif h == PATCHED_EXE_HASH and have_backup:
        print('already patched (re-running from backed-up originals)...')
    elif force and have_backup:
        print('WARNING: exe hash mismatch, --force given, continuing from backup...')
    else:
        print(f'ERROR: unsupported COGMIND.exe (SHA256 {h}).')
        print('This patch is verified only for Cogmind Beta 17.1 build 260906a.')
        print('Restore pristine files via Steam (Verify integrity) and retry.')
        return 1
    wdir = work_dir(game)
    wdir.mkdir(parents=True, exist_ok=True)
    env = dict(os.environ)
    env['COGMIND_DIR'] = str(game)
    env['COGMIND_BACKUP'] = str(bdir)
    env['COGMIND_WORK'] = str(wdir)
    env['PYTHONIOENCODING'] = 'utf-8'
    for s in STEPS:
        print(f'=== {s} ===', flush=True)
        step_path = str(STEPS_DIR / s)
        if getattr(sys, 'frozen', False):
            cmd = [sys.executable, '--run-step', step_path]
        else:
            cmd = [sys.executable, str(pathlib.Path(__file__).resolve()), '--run-step', step_path]
        r = subprocess.run(cmd, env=env)
        if r.returncode != 0:
            print(f'FAILED at {s}')
            print(f'Run: python patch.py --game "{game}" --restore  to undo.')
            return 1
    h2 = sha256(exe).upper()
    if h2 == PATCHED_EXE_HASH:
        print('PATCH OK: exe hash matches expected patched build.')
    else:
        print(f'WARNING: exe hash after patch {h2[:16]}... != expected {PATCHED_EXE_HASH[:16]}...')
    print('Done. Launch Cogmind from Steam as usual.')
    print('Note: first launch on the title/new-game path plays a ~1-2 min boot')
    print('animation during which the window may look unresponsive — that is normal.')
    return 0


def main():
    if '--run-step' in sys.argv:
        import runpy
        i = sys.argv.index('--run-step')
        try:
            runpy.run_path(sys.argv[i + 1], run_name='__main__')
        except SystemExit as e:
            return e.code if isinstance(e.code, int) else 0
        return 0
    ap = argparse.ArgumentParser(description='Cogmind RU localization patcher')
    ap.add_argument('--game', help='path to Cogmind folder (auto-detected from Steam if omitted)')
    ap.add_argument('--restore', action='store_true', help='restore pristine files from backup')
    ap.add_argument('--check', action='store_true', help='report patch status / verify hashes')
    ap.add_argument('--force', action='store_true', help='patch even if exe hash differs (backup required)')
    args = ap.parse_args()
    game = pathlib.Path(args.game) if args.game else find_game()
    if game is None or not (game / 'COGMIND.exe').exists():
        print('ERROR: Cogmind folder not found.')
        print('Pass it explicitly: python patch.py --game "G:\\SteamLibrary\\steamapps\\common\\Cogmind"')
        return 1
    print(f'game folder: {game}')
    if args.restore:
        if game_running():
            print('ERROR: Cogmind is running. Close the game first.')
            return 1
        return do_restore(game)
    if args.check:
        return do_check(game)
    return do_patch(game, force=args.force)


if __name__ == '__main__':
    sys.exit(main())
