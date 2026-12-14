"""Trích xuất đường nét từ ảnh."""
import cv2
import numpy as np


def pencil_sketch(img: np.ndarray, detail: int) -> np.ndarray:
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    inv = 255 - gray
    ksize = max(3, int(51 - detail * 0.45))
    if ksize % 2 == 0:
        ksize += 1
    blurred = cv2.GaussianBlur(inv, (ksize, ksize), 0)
    sketch = cv2.divide(gray, 255 - blurred, scale=256)
    _, sketch = cv2.threshold(sketch, 200, 255, cv2.THRESH_TRUNC)
    return sketch


def canny_edge(img: np.ndarray, detail: int) -> np.ndarray:
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    gray = cv2.medianBlur(gray, 5)
    low = max(10, int(150 - detail * 1.3))
    high = low * 2.5
    edges = cv2.Canny(gray, low, high)
    return cv2.bitwise_not(edges)


def adaptive_threshold(img: np.ndarray, detail: int) -> np.ndarray:
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    gray = cv2.medianBlur(gray, 5)
    block = max(3, int(31 - detail * 0.2))
    if block % 2 == 0:
        block += 1
    return cv2.adaptiveThreshold(gray, 255, cv2.ADAPTIVE_THRESH_MEAN_C,
                                 cv2.THRESH_BINARY, block, 7)


def xdog_effect(img: np.ndarray, detail: int) -> np.ndarray:
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY).astype(np.float32) / 255.0
    sigma, k = 1.0, 1.6
    p = 15 + (100 - detail) * 0.3
    g1 = cv2.GaussianBlur(gray, (0, 0), sigma)
    g2 = cv2.GaussianBlur(gray, (0, 0), sigma * k)
    dog = g1 - 0.98 * g2
    result = np.where(dog >= (1 + p) * dog.mean(), 1.0,
                      1.0 + np.tanh(p * (dog - 0.02)))
    return np.clip(result * 255, 0, 255).astype(np.uint8)


METHODS = {
    "pencil": pencil_sketch,
    "canny": canny_edge,
    "adaptive": adaptive_threshold,
    "xdog": xdog_effect,
}


def extract_lines(img: np.ndarray, method: str, detail: int, thickness: int) -> np.ndarray:
    fn = METHODS.get(method, pencil_sketch)
    result = fn(img, detail)
    if thickness > 1 and len(result.shape) == 2:
        kernel = np.ones((thickness, thickness), np.uint8)
        result = cv2.erode(result, kernel, iterations=1)
    return result
