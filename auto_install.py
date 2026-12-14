"""
Tự động cài thư viện khi chạy source.
Khi chạy EXE: bỏ qua hoàn toàn (mọi thứ đã đóng gói sẵn).
"""
import sys
import subprocess
import importlib

REQUIRED_PACKAGES = {
    "cv2": "opencv-python",
    "numpy": "numpy",
    "PIL": "Pillow",
    "fitz": "pymupdf",
    "rembg": "rembg",
    "ezdxf": "ezdxf",
    "onnxruntime": "onnxruntime",
}


def is_running_as_exe() -> bool:
    return getattr(sys, 'frozen', False) and hasattr(sys, '_MEIPASS')


def is_package_installed(name: str) -> bool:
    try:
        importlib.import_module(name)
        return True
    except ImportError:
        return False


def install_package(pkg: str) -> bool:
    try:
        print(f"[auto-install] Đang cài: {pkg}...")
        result = subprocess.run(
            [sys.executable, "-m", "pip", "install", pkg],
            capture_output=True, text=True, timeout=600
        )
        if result.returncode == 0:
            print(f"[auto-install] ✓ {pkg}")
            return True
        print(f"[auto-install] ✗ {pkg}: {result.stderr[:300]}")
        return False
    except Exception as e:
        print(f"[auto-install] ✗ {pkg}: {e}")
        return False


def check_and_install_all():
    missing = [p for imp, p in REQUIRED_PACKAGES.items()
               if not is_package_installed(imp)]
    if not missing:
        return True, []
    print(f"[auto-install] Thiếu {len(missing)} thư viện: {', '.join(missing)}")
    failed = [p for p in missing if not install_package(p)]
    return len(failed) == 0, failed


def ensure_dependencies_smart():
    # Khi chạy EXE: mọi thứ đã đóng gói sẵn -> bỏ qua
    if is_running_as_exe():
        return
    ok, failed = check_and_install_all()
    if not ok:
        print(f"Không thể cài: {failed}")
        sys.exit(1)