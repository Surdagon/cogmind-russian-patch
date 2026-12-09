#!/usr/bin/env python3
"""Build the standalone cogmind-russian-patch.exe (PyInstaller onefile).

Usage:  pip install pyinstaller pillow pefile
        python build_exe.py
Output: dist/cogmind-russian-patch.exe
"""
import pathlib
import PyInstaller.__main__ as pm

ROOT = pathlib.Path(__file__).resolve().parent
step_modules = sorted(p.stem for p in (ROOT / 'src' / 'steps').glob('*.py'))
hidden = (['pefile', 'PIL', 'PIL.Image', 'glyphs_ru', 'translations',
           'desc_translations', 'dialogue_translations', 'msg_translations']
          + step_modules)
args = ['--onefile', '--name', 'cogmind-russian-patch',
        '--distpath', str(ROOT / 'dist'),
        '--workpath', str(ROOT / 'build' / 'pyi'),
        '--specpath', str(ROOT / 'build'),
        '--add-data', f"{ROOT / 'src'};src",
        str(ROOT / 'patch.py')]
for m in hidden:
    args += ['--hidden-import', m]
pm.run(args)
print('built:', ROOT / 'dist' / 'cogmind-russian-patch.exe')
