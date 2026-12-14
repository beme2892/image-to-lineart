"""
Image to Line Art - Entry point
- Chạy source: tự động cài dependencies
- Chạy EXE: trỏ U2NET_HOME vào model nhúng sẵn
"""
import sys
import os

# Khi chạy EXE, thêm thư mục tạm _MEIPASS vào sys.path để tìm src
if getattr(sys, 'frozen', False) and hasattr(sys, '_MEIPASS'):
    base_path = sys._MEIPASS
    if base_path not in sys.path:
        sys.path.insert(0, base_path)
    # Trỏ U2NET_HOME vào model nhúng
    bundled = os.path.join(base_path, 'u2net_models')
    if os.path.isdir(bundled):
        os.environ['U2NET_HOME'] = bundled
else:
    # Chạy source
    ROOT_DIR = os.path.dirname(os.path.abspath(__file__))
    if ROOT_DIR not in sys.path:
        sys.path.insert(0, ROOT_DIR)

# Tự động cài dependencies TRƯỚC khi import thư viện nặng
from src.auto_install import ensure_dependencies_smart
ensure_dependencies_smart()

from src.app import main

if __name__ == "__main__":
    main()
