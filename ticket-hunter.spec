# -*- mode: python ; coding: utf-8 -*-

a = Analysis(
    ['gui_main.py'],
    pathex=[],
    binaries=[],
    datas=[],
    hiddenimports=[
        'playwright.sync_api',
        'playwright._impl',
        'playwright._impl._api_types',
        'linebot.v3.messaging',
    ],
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
    [],
    exclude_binaries=True,
    name='ticket-hunter',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=True,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)

coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name='ticket-hunter',
)

app = BUNDLE(
    coll,
    name='Ticket Hunter.app',
    icon=None,
    bundle_identifier='com.example.ticket-hunter',
    info_plist={
        'NSHighResolutionCapable': 'True',
        'CFBundleShortVersionString': '1.0.0',
        'CFBundleName': 'Ticket Hunter',
        'CFBundleDisplayName': 'Ticket Hunter',
        'NSRequiresAquaSystemAppearance': 'False',
    },
)
