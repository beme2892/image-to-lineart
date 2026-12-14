"""Chẩn đoán môi trường (tùy chọn)."""
import sys
import os
import platform
import subprocess

MIN_PYTHON = (3, 9)
REQUIRED_MODEL = "u2net.onnx"


def check_python_version():
    v = sys.version_info[:2]
    return (v >= MIN_PYTHON, f"Python {v[0]}.{v[1]}")


def check_pip():
    try:
        r = subprocess.run([sys.executable, "-m", "pip", "--version"],
                           capture_output=True, text=True, timeout=10)
        return (r.returncode == 0, r.stdout.strip() or "pip lỗi")
    except Exception as e:
        return (False, str(e))


def get_rembg_model_path():
    base = os.environ.get("U2NET_HOME", os.path.join(os.path.expanduser("~"), ".u2net"))
    return os.path.join(base, REQUIRED_MODEL)


def check_rembg_model():
    path = get_rembg_model_path()
    if os.path.exists(path):
        size = os.path.getsize(path) / (1024 * 1024)
        return (True, f"{REQUIRED_MODEL} ({size:.0f} MB)")
    return (False, f"{REQUIRED_MODEL} chưa có")


def print_diagnostic():
    checks = {
        "Python": check_python_version(),
        "pip": check_pip(),
        "rembg model": check_rembg_model(),
        "Hệ điều hành": (True, f"{platform.system()} {platform.release()}"),
        "Chế độ": (True, "EXE" if getattr(sys, 'frozen', False) else "source"),
    }
    print("\n" + "=" * 55)
    print("KIỂM TRA MÔI TRƯỜNG".center(55))
    print("=" * 55)
    for name, (ok, msg) in checks.items():
        print(f"  {'✓' if ok else '✗'} {name:<15}: {msg}")
    print("=" * 55)


if __name__ == "__main__":
    print_diagnostic()