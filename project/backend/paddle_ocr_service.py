import requests
import os

PADDLE_OCR_URL = os.getenv("PADDLE_OCR_URL", "http://127.0.0.1:8001/ocr")

class PaddleOCRService:
    @staticmethod
    def get_ocr_data(image_bytes: bytes) -> dict:
        """Sends image to PaddleOCR backend and returns the full response dictionary."""
        try:
            files = {'file': ('image.png', image_bytes, 'image/png')}
            response = requests.post(PADDLE_OCR_URL, files=files, timeout=30)
            
            if response.status_code == 200:
                return response.json()
            else:
                print(f"PaddleOCR error: {response.status_code} - {response.text}")
                return None
        except Exception as e:
            print(f"Failed to connect to PaddleOCR: {e}")
            return None

    @staticmethod
    def extract_text(image_bytes: bytes) -> str:
        """Sends image to PaddleOCR backend and returns extracted text."""
        result = PaddleOCRService.get_ocr_data(image_bytes)
        if result and "ocr_lines" in result:
            return "\n".join(result["ocr_lines"])
        return ""
