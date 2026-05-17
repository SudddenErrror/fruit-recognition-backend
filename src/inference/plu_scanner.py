import cv2
import numpy as np
from pyzbar.pyzbar import decode
from functools import lru_cache


class PLUScanner:
    def scan(self, image: bytes) -> str | None:
        np_img = np.frombuffer(image, np.uint8)
        img = cv2.imdecode(np_img, cv2.IMREAD_COLOR)

        barcodes = decode(img)

        if not barcodes:
            return None

        return barcodes[0].data.decode('utf-8')


@lru_cache()
def get_plu_scanner() -> PLUScanner:
    return PLUScanner()
