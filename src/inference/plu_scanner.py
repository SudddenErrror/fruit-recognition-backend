import cv2
import numpy as np
import pytesseract
import re
from functools import lru_cache

# Путь к tesseract на Windows
pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'


class PLUScanner:
    def scan(self, image: bytes) -> str | None:
        np_img = np.frombuffer(image, np.uint8)
        img = cv2.imdecode(np_img, cv2.IMREAD_COLOR)

        result = self._find_plu(img)
        if result:
            return result

        h = img.shape[0]
        bottom = img[int(h * 0.6):, :]
        return self._find_plu(bottom)

    def _find_plu(self, img) -> str | None:
        h, w = img.shape[:2]
        if w > 800:
            scale = 800 / w
            img = cv2.resize(img, (800, int(h * scale)), interpolation=cv2.INTER_AREA)

        # Увеличиваем для OCR
        img = cv2.resize(img, None, fx=3, fy=3, interpolation=cv2.INTER_CUBIC)

        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

        results = []

        _, thresh1 = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        results.append(self._ocr(thresh1))

        _, thresh2 = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)
        results.append(self._ocr(thresh2))

        kernel = np.array([[0, -1, 0], [-1, 5, -1], [0, -1, 0]])
        sharpened = cv2.filter2D(gray, -1, kernel)
        results.append(self._ocr(sharpened))

        for r in results:
            if r:
                return r
        return None

    def _ocr(self, img) -> str | None:
        text = pytesseract.image_to_string(img, config='--psm 6 digits')
        matches = re.findall(r'\b[34]\d{3}\b', text)
        return matches[0] if matches else None


@lru_cache()
def get_plu_scanner() -> PLUScanner:
    return PLUScanner()
