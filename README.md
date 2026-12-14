# 🎨 Image to Line Art

Chuyển ảnh/PDF thành bản vẽ đơn nét và xuất file DXF cho CAD.

## ✨ Tính năng

- 📂 Đầu vào: JPG, PNG, BMP, **PDF** (chọn trang)
- 🤖 **Tự động tách nền** bằng AI (chạy offline)
- ✏️ 4 phương pháp: Bút chì, Canny, Adaptive, XDoG
- 💾 Xuất **DXF** (AutoCAD, BricsCAD, ZWCAD, LibreCAD…)
- ⚡ EXE chạy ngay — không cần cài Python hay thư viện

## 🚀 Cách dùng

### Cách 1: Tải EXE (khuyến nghị)

1. Vào [Releases](../../releases/latest)
2. Tải `ImageToLineArt.exe`
3. Nhấp đúp để chạy — không cần cài thêm gì

> Lần đầu mở, Windows SmartScreen có thể cảnh báo → **More info → Run anyway**.

### Cách 2: Chạy từ source

```bash
git clone <repo-url>
cd image-to-lineart
python main.py