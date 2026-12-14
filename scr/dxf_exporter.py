"""Xuất bản vẽ nét thành file DXF."""
import cv2
import numpy as np
import ezdxf


def lineart_to_dxf(line_image: np.ndarray, output_path: str, min_area: float = 5.0):
    """
    Chuyển ảnh nét (trắng/đen) thành file DXF.
    """
    if len(line_image.shape) == 3:
        gray = cv2.cvtColor(line_image, cv2.COLOR_BGR2GRAY)
    else:
        gray = line_image

    _, binary = cv2.threshold(gray, 127, 255, cv2.THRESH_BINARY_INV)
    contours, _ = cv2.findContours(binary, cv2.RETR_LIST, cv2.CHAIN_APPROX_SIMPLE)

    doc = ezdxf.new('R2010')
    doc.header['$INSUNITS'] = 4  # mm
    msp = doc.modelspace()

    height = gray.shape[0]

    for cnt in contours:
        if cv2.contourArea(cnt) < min_area:
            continue
        pts = [(float(p[0][0]), float(height - p[0][1])) for p in cnt]
        if len(pts) < 2:
            continue
        msp.add_lwpolyline(pts, close=True)

    doc.saveas(output_path)
    return output_path