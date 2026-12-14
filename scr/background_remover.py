"""Tách nền tự động bằng rembg."""
import numpy as np
import cv2


def remove_background(image_bgr: np.ndarray) -> np.ndarray:
    """Tách nền, trả về ảnh BGR với nền trắng."""
    from rembg import remove

    image_rgb = cv2.cvtColor(image_bgr, cv2.COLOR_BGR2RGB)
    result_rgba = remove(image_rgb)

    rgb = result_rgba[:, :, :3].astype(np.float32)
    alpha = (result_rgba[:, :, 3:4].astype(np.float32)) / 255.0
    white = np.ones_like(rgb) * 255.0
    composed = rgb * alpha + white * (1 - alpha)

    return cv2.cvtColor(composed.astype(np.uint8), cv2.COLOR_RGB2BGR)
