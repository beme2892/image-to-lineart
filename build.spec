# build.spec — Đóng gói EXE kèm model u2net
import os
from PyInstaller.utils.hooks import collect_all

block_cipher = None

datas, binaries, hiddenimports = [], [], []
for pkg in ['rembg', 'onnxruntime', 'pymupdf', 'fitz', 'ezdxf', 'cv2', 'PIL']:
    try:
        d, b, h = collect_all(pkg)
        datas += d
        binaries += b
        hiddenimports += h
    except Exception as e:
        print(f"Warn {pkg}: {e}")

# Đảm bảo tất cả module gốc được đóng gói
hiddenimports += [
    'PIL._tkinter_finder',
    'app',
    'auto_install',
    'pdf_loader',
    'background_remover',
    'line_extractor',
    'dxf_exporter',
]

MODEL_SRC = os.path.abspath('u2net_models')
if os.path.isdir(MODEL_SRC):
    datas.append((MODEL_SRC, 'u2net_models'))
    print(f"[build.spec] Nhúng model: {MODEL_SRC}")

a = Analysis(
    ['main.py'],
    pathex=[os.path.abspath('.')],
    binaries=binaries,
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=['matplotlib', 'scipy', 'pandas', 'IPython',
              'jupyter', 'notebook', 'tkinter.test', 'pytest'],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz, a.scripts, a.binaries, a.zipfiles, a.datas, [],
    name='ImageToLineArt',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)