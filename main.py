"""
Image to Line Art - Entry point
- Chạy source: tự động cài dependencies
- Chạy EXE: trỏ U2NET_HOME vào model nhúng sẵn
"""
import sys
import os

ROOT_DIR = os.path.dirname(os.path.abspath(__file__))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

# Trỏ U2NET_HOME vào thư mục model nhúng trong EXE (chạy offline)
if getattr(sys, 'frozen', False) and hasattr(sys, '_MEIPASS'):
    bundled = os.path.join(sys._MEIPASS, 'u2net_models')
    if os.path.isdir(bundled):
        os.environ['U2NET_HOME'] = bundled
        print(f"[main] U2NET_HOME = {bundled}")

# Tự động cài dependencies TRƯỚC khi import thư viện nặng
from src.auto_install import ensure_dependencies_smart
ensure_dependencies_smart()

from src.app import main

if __name__ == "__main__":
    main()