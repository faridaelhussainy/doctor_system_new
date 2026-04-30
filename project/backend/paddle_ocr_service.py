import requests
import os

_DEFAULT_OCR = "http://127.0.0.1:8001/ocr"


def _paddle_base_url() -> str:
    b = os.getenv("PADDLE_OCR_BASE", "").strip().rstrip("/")
    if b:
        return b
    legacy = os.getenv("PADDLE_OCR_URL", _DEFAULT_OCR).strip()
    if legacy.endswith("/ocr"):
        return legacy[: -len("/ocr")]
    return legacy.rstrip("/")


PADDLE_OCR_BASE = _paddle_base_url()
PADDLE_OCR_URL = os.getenv("PADDLE_OCR_URL", f"{PADDLE_OCR_BASE}/ocr")
MEDICAL_REPORT_PROCESS_URL = os.getenv(
    "PADDLE_MEDICAL_REPORT_URL", f"{PADDLE_OCR_BASE}/medical-report/process"
)


class PaddleOCRService:
    @staticmethod
    def get_ocr_data(image_bytes: bytes) -> dict:
        """Sends image to PaddleOCR backend and returns the full response dictionary."""
        try:
            files = {'file': ('image.png', image_bytes, 'image/png')}
            # Paddle first-call model warmup can exceed 30s on CPU/Windows.
            response = requests.post(PADDLE_OCR_URL, files=files, timeout=180)
            
            if response.status_code == 200:
                return response.json()
            else:
                print(f"PaddleOCR error: {response.status_code} - {response.text}")
                return None
        except Exception as e:
            print(f"Failed to connect to PaddleOCR: {e}")
            return None

    @staticmethod
    def process_medical_document(
        file_bytes: bytes,
        filename: str = "upload",
        content_type: str = "application/octet-stream",
    ) -> dict | None:
        """Full structured OCR + parse (images + PDFs) from the Paddle OCR microservice."""
        try:
            files = {"file": (filename, file_bytes, content_type)}
            response = requests.post(MEDICAL_REPORT_PROCESS_URL, files=files, timeout=300)
            if response.status_code == 200:
                return response.json()
            print(
                f"Medical report OCR error: {response.status_code} - {response.text}"
            )
            return None
        except Exception as e:
            print(f"Failed medical report OCR: {e}")
            return None

    @staticmethod
    def extract_text(image_bytes: bytes) -> str:
        """Sends image to PaddleOCR backend and returns extracted text."""
        result = PaddleOCRService.get_ocr_data(image_bytes)
        if result and "ocr_lines" in result:
            return "\n".join(result["ocr_lines"])
        return ""
