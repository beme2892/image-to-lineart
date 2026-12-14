"""Chuyển PDF thành ảnh BGR (numpy array)."""
import numpy as np
import pymupdf


def pdf_to_image(pdf_path: str, page_index: int = 0, dpi: int = 200) -> np.ndarray:
    """Đọc trang PDF (0-based) và trả về ảnh BGR."""
    doc = pymupdf.open(pdf_path)
    try:
        if page_index < 0 or page_index >= len(doc):
            raise ValueError(f"Trang {page_index} không tồn tại (PDF có {len(doc)} trang)")
        page = doc[page_index]
        pix = page.get_pixmap(dpi=dpi)
        arr = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width, pix.n)
        if pix.n == 4:
            arr = arr[:, :, :3]
        return arr[:, :, ::-1].copy()  # RGB → BGR
    finally:
        doc.close()


def get_pdf_page_count(pdf_path: str) -> int:
    doc = pymupdf.open(pdf_path)
    try:
        return len(doc)
    finally:
        doc.close()