"""
Image to Line Art - Entry point
"""
import sys
import os

# Khi chạy EXE: trỏ U2NET_HOME vào model nhúng sẵn
if getattr(sys, 'frozen', False) and hasattr(sys, '_MEIPASS'):
    bundled = os.path.join(sys._MEIPASS, 'u2net_models')
    if os.path.isdir(bundled):
        os.environ['U2NET_HOME'] = bundled
        print(f"[main] U2NET_HOME = {bundled}")

# Tự động cài dependencies khi chạy từ source (bỏ qua khi chạy EXE)
from auto_install import ensure_dependencies_smart
ensure_dependencies_smart()

from app import main

if __name__ == "__main__":
    main()