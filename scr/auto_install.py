"""
Tự động kiểm tra và cài đặt thư viện còn thiếu.
- Chạy source: tự động pip install
- Chạy EXE: kiểm tra, báo lỗi nếu thiếu (không thể cài)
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


def is_package_installed(import_name: str) -> bool:
    try:
        importlib.import_module(import_name)
        return True
    except ImportError:
        return False


def install_package(package_name: str) -> bool:
    try:
        print(f"[auto-install] Đang cài: {package_name}...")
        result = subprocess.run(
            [sys.executable, "-m", "pip", "install", package_name],
            capture_output=True, text=True, timeout=600
        )
        if result.returncode == 0:
            print(f"[auto-install] ✓ {package_name}")
            return True
        print(f"[auto-install] ✗ Lỗi: {result.stderr[:500]}")
        return False
    except subprocess.TimeoutExpired:
        print(f"[auto-install] ✗ Timeout: {package_name}")
        return False
    except Exception as e:
        print(f"[auto-install] ✗ Exception: {e}")
        return False


def check_and_install_all() -> tuple[bool, list[str]]:
    missing = [pip for imp, pip in REQUIRED_PACKAGES.items()
               if not is_package_installed(imp)]
    if not missing:
        return True, []
    print(f"[auto-install] Thiếu {len(missing)} thư viện: {', '.join(missing)}")
    failed = [pkg for pkg in missing if not install_package(pkg)]
    return len(failed) == 0, failed


def _show_error_dialog(title: str, msg: str):
    try:
        import tkinter as tk
        from tkinter import messagebox
        root = tk.Tk(); root.withdraw()
        messagebox.showerror(title, msg)
        root.destroy()
    except Exception:
        print(f"\n[ERROR] {title}: {msg}\n")


def ensure_dependencies_smart():
    ok, failed = check_and_install_all()
    if ok:
        return
    if is_running_as_exe():
        _show_error_dialog(
            "Thiếu thư viện",
            f"File EXE thiếu: {', '.join(failed)}\n"
            f"Vui lòng tải lại bản mới nhất từ GitHub Releases."
        )
    else:
        _show_error_dialog(
            "Không thể cài thư viện",
            f"Thất bại: {', '.join(failed)}\n\n"
            f"Chạy tay:\npip install {' '.join(failed)}"
        )
    sys.exit(1)