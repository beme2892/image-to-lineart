"""Giao diện chính của ứng dụng."""
import os
import traceback
import tkinter as tk
from tkinter import filedialog, messagebox

import cv2
import numpy as np
from PIL import Image, ImageTk

from .pdf_loader import pdf_to_image, get_pdf_page_count
from .background_remover import remove_background
from .line_extractor import extract_lines
from .dxf_exporter import lineart_to_dxf


class ImageToLineArtApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Image → Line Art → DXF")
        self.root.geometry("1200x800")
        self.root.configure(bg="#2b2b2b")

        self.original_image = None
        self.no_bg_image = None
        self.processed_image = None
        self.current_file = None

        self._build_ui()

    def _build_ui(self):
        top = tk.Frame(self.root, bg="#3c3f41")
        top.pack(side=tk.TOP, fill=tk.X, padx=8, pady=8)

        tk.Button(top, text="📂 Mở ảnh / PDF", command=self.open_file,
                  bg="#4CAF50", fg="white", font=("Arial", 11, "bold"),
                  padx=12, pady=6).pack(side=tk.LEFT, padx=4)

        tk.Label(top, text="Phương pháp:", bg="#3c3f41", fg="white",
                 font=("Arial", 10)).pack(side=tk.LEFT, padx=(15, 4))

        self.method_var = tk.StringVar(value="pencil")
        for label, val in [("Bút chì", "pencil"), ("Canny", "canny"),
                           ("Adaptive", "adaptive"), ("XDoG", "xdog")]:
            tk.Radiobutton(top, text=label, variable=self.method_var, value=val,
                           bg="#3c3f41", fg="white", selectcolor="#3c3f41",
                           command=self.reprocess).pack(side=tk.LEFT)

        params = tk.Frame(self.root, bg="#3c3f41")
        params.pack(side=tk.TOP, fill=tk.X, padx=8, pady=(0, 8))

        tk.Label(params, text="Độ đậm nét:", bg="#3c3f41", fg="white").pack(side=tk.LEFT, padx=(4, 4))
        self.thickness_var = tk.IntVar(value=1)
        tk.Scale(params, from_=1, to=5, orient=tk.HORIZONTAL,
                 variable=self.thickness_var, bg="#3c3f41", fg="white",
                 highlightthickness=0, length=150,
                 command=lambda _: self.reprocess()).pack(side=tk.LEFT, padx=4)

        tk.Label(params, text="Chi tiết:", bg="#3c3f41", fg="white").pack(side=tk.LEFT, padx=(15, 4))
        self.detail_var = tk.IntVar(value=50)
        tk.Scale(params, from_=1, to=100, orient=tk.HORIZONTAL,
                 variable=self.detail_var, bg="#3c3f41", fg="white",
                 highlightthickness=0, length=150,
                 command=lambda _: self.reprocess()).pack(side=tk.LEFT, padx=4)

        tk.Button(params, text="💾 Lưu PNG", command=self.save_png,
                  bg="#2196F3", fg="white", font=("Arial", 10, "bold"),
                  padx=10, pady=4).pack(side=tk.LEFT, padx=8)

        tk.Button(params, text="📐 Xuất DXF", command=self.export_dxf,
                  bg="#FF9800", fg="white", font=("Arial", 10, "bold"),
                  padx=10, pady=4).pack(side=tk.LEFT, padx=4)

        body = tk.Frame(self.root, bg="#2b2b2b")
        body.pack(fill=tk.BOTH, expand=True, padx=8, pady=8)

        left = tk.LabelFrame(body, text=" Ảnh gốc / Đã tách nền ",
                             bg="#2b2b2b", fg="white", font=("Arial", 11, "bold"))
        left.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=4)

        self.left_label = tk.Label(left, bg="#1e1e1e", fg="#888",
                                   text="Chưa có ảnh", font=("Arial", 12))
        self.left_label.pack(fill=tk.BOTH, expand=True, padx=4, pady=4)

        right = tk.LabelFrame(body, text=" Bản vẽ đơn nét ",
                              bg="#2b2b2b", fg="white", font=("Arial", 11, "bold"))
        right.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=4)

        self.right_label = tk.Label(right, bg="#1e1e1e", fg="#888",
                                    text="Kết quả sẽ ở đây", font=("Arial", 12))
        self.right_label.pack(fill=tk.BOTH, expand=True, padx=4, pady=4)

        self.status = tk.Label(self.root, text="Sẵn sàng", bg="#1e1e1e", fg="#4CAF50",
                               anchor=tk.W, font=("Arial", 9))
        self.status.pack(side=tk.BOTTOM, fill=tk.X)

    def _set_status(self, msg: str, color="#4CAF50"):
        self.status.config(text=msg, fg=color)
        self.root.update_idletasks()

    def _show_image(self, img_bgr_or_gray: np.ndarray, label: tk.Label):
        if img_bgr_or_gray is None:
            return
        if len(img_bgr_or_gray.shape) == 2:
            pil = Image.fromarray(img_bgr_or_gray)
        else:
            pil = Image.fromarray(cv2.cvtColor(img_bgr_or_gray, cv2.COLOR_BGR2RGB))
        label.update_idletasks()
        w = max(label.winfo_width(), 400)
        h = max(label.winfo_height(), 400)
        pil.thumbnail((w - 10, h - 10), Image.LANCZOS)
        tkimg = ImageTk.PhotoImage(pil)
        label.config(image=tkimg, text="")
        label.image = tkimg

    def open_file(self):
        path = filedialog.askopenfilename(
            filetypes=[
                ("Ảnh & PDF", "*.jpg *.jpeg *.png *.bmp *.tiff *.webp *.pdf"),
                ("Images", "*.jpg *.jpeg *.png *.bmp *.tiff *.webp"),
                ("PDF", "*.pdf"),
                ("All", "*.*"),
            ]
        )
        if not path:
            return

        try:
            self._set_status("Đang đọc file...")
            ext = os.path.splitext(path)[1].lower()

            if ext == ".pdf":
                n = get_pdf_page_count(path)
                page = 0
                if n > 1:
                    page = self._ask_page_number(n)
                    if page is None:
                        return
                img = pdf_to_image(path, page, dpi=200)
            else:
                img = cv2.imdecode(np.fromfile(path, dtype=np.uint8), cv2.IMREAD_COLOR)
                if img is None:
                    raise ValueError("Không đọc được ảnh")

            self.current_file = path
            self.original_image = img

            self._set_status("Đang tách nền tự động...")
            self.root.update_idletasks()
            try:
                self.no_bg_image = remove_background(img)
            except Exception as e:
                print(f"[warn] Tách nền thất bại, dùng ảnh gốc: {e}")
                self.no_bg_image = img.copy()

            self._show_image(self.no_bg_image, self.left_label)
            self.reprocess()
            self._set_status(f"Đã tải: {os.path.basename(path)}")

        except Exception as e:
            traceback.print_exc()
            messagebox.showerror("Lỗi", f"Không mở được file:\n{e}")
            self._set_status("Lỗi đọc file", "#F44336")

    def _ask_page_number(self, total: int):
        dlg = tk.Toplevel(self.root)
        dlg.title("Chọn trang PDF")
        dlg.geometry("300x130")
        dlg.configure(bg="#2b2b2b")
        dlg.grab_set()

        tk.Label(dlg, text=f"PDF có {total} trang. Nhập số trang (1-{total}):",
                 bg="#2b2b2b", fg="white").pack(pady=10)
        var = tk.IntVar(value=1)
        tk.Spinbox(dlg, from_=1, to=total, textvariable=var, width=10).pack()
        result = {"value": None}

        def ok():
            try:
                p = var.get()
                if 1 <= p <= total:
                    result["value"] = p - 1
                    dlg.destroy()
            except Exception:
                pass

        tk.Button(dlg, text="OK", command=ok, bg="#4CAF50", fg="white",
                  width=10).pack(pady=8)
        self.root.wait_window(dlg)
        return result["value"]

    def reprocess(self):
        if self.no_bg_image is None:
            return
        try:
            method = self.method_var.get()
            self.processed_image = extract_lines(
                self.no_bg_image, method,
                self.detail_var.get(), self.thickness_var.get()
            )
            self._show_image(self.processed_image, self.right_label)
            self._set_status(f"Đã xử lý ({method})")
        except Exception as e:
            traceback.print_exc()
            self._set_status(f"Lỗi xử lý: {e}", "#F44336")

    def save_png(self):
        if self.processed_image is None:
            messagebox.showwarning("Chưa có kết quả", "Hãy mở file và xử lý trước.")
            return
        path = filedialog.asksaveasfilename(
            defaultextension=".png",
            filetypes=[("PNG", "*.png"), ("JPEG", "*.jpg"), ("BMP", "*.bmp")]
        )
        if not path:
            return
        ext = os.path.splitext(path)[1]
        ok, buf = cv2.imencode(ext, self.processed_image)
        if ok:
            buf.tofile(path)
            self._set_status(f"Đã lưu: {path}")
            messagebox.showinfo("OK", f"Đã lưu:\n{path}")

    def export_dxf(self):
        if self.processed_image is None:
            messagebox.showwarning("Chưa có kết quả", "Hãy mở file và xử lý trước.")
            return
        path = filedialog.asksaveasfilename(
            defaultextension=".dxf",
            filetypes=[("DXF", "*.dxf")]
        )
        if not path:
            return
        try:
            self._set_status("Đang xuất DXF...")
            lineart_to_dxf(self.processed_image, path)
            messagebox.showinfo("Xuất xong", f"Đã lưu DXF:\n{path}")
            self._set_status("Xuất DXF thành công")
        except Exception as e:
            traceback.print_exc()
            messagebox.showerror("Lỗi xuất DXF", str(e))
            self._set_status("Lỗi xuất DXF", "#F44336")


def main():
    root = tk.Tk()
    ImageToLineArtApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
