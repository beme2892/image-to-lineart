# build.spec — Đóng gói EXE kèm model u2net và package src
import os
import sys
from PyInstaller.utils.hooks import collect_all, collect_submodules

block_cipher = None

# 1. Thu thập các thư viện nặng
datas, binaries, hiddenimports = [], [], []
for pkg in ['rembg', 'onnxruntime', 'pymupdf', 'fitz', 'ezdxf', 'cv2', 'PIL']:
    try:
        d, b, h = collect_all(pkg)
        datas += d
        binaries += b
        hiddenimports += h
    except Exception as e:
        print(f"Warn collect {pkg}: {e}")

# 2. Đảm bảo toàn bộ module trong src/ được đóng gói
#    collect_submodules('src') sẽ tự động tìm tất cả file .py trong src/
try:
    src_modules = collect_submodules('src')
    hiddenimports += src_modules
    print(f"[build.spec] Đã thêm {len(src_modules)} module src: {src_modules}")
except Exception as e:
    print(f"[build.spec] Lỗi collect_submodules('src'): {e}")
    # Dự phòng: liệt kê thủ công
    hiddenimports += [
        'src', 'src.auto_install', 'src.app', 'src.pdf_loader',
        'src.background_remover', 'src.line_extractor', 'src.dxf_exporter',
    ]

hiddenimports += ['PIL._tkinter_finder']

# 3. Nhúng model u2net
MODEL_SRC = os.path.abspath('u2net_models')
if os.path.isdir(MODEL_SRC):
    datas.append((MODEL_SRC, 'u2net_models'))
    print(f"[build.spec] Nhúng model: {MODEL_SRC}")
else:
    print("[build.spec] CẢNH BÁO: không có u2net_models/ → EXE sẽ tải model khi chạy!")

# 4. Đảm bảo thư mục src có trong datas (đề phòng)
SRC_DIR = os.path.abspath('src')
if os.path.isdir(SRC_DIR):
    datas.append((SRC_DIR, 'src'))
    print(f"[build.spec] Nhúng src: {SRC_DIR}")

a = Analysis(
    ['main.py'],
    pathex=[
        os.path.abspath('.'),
        os.path.abspath('src'),
    ],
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
