# -*- mode: python ; coding: utf-8 -*-


a = Analysis(
    ['C:/Users/29674/Doubao/chats/2026-12-03/new-chat-1/app/壁纸流.py'],
    pathex=[],
    binaries=[],
    datas=[('C:/Users/29674/Doubao/chats/2026-12-03/new-chat-1/x_site', 'site')],
    hiddenimports=[],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
    optimize=0,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name='壁纸流',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=['C:/Users/29674/Doubao/chats/2026-12-03/new-chat-1/app/build_tmp/icon.ico'],
)
