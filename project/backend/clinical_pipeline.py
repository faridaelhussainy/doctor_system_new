"""
Strict sequential pipeline:

OCR → MedGemma (structured JSON) → Feature Validation → Feature Mapping
  → Prediabetes Model → Complications Model → SHAP → Progression Forecast
"""
from __future__ import annotations

from typing import Optional

from paddle_ocr_service import PaddleOCRService
import pipeline_store
from medgemma_service import extract_structured_features_from_ocr
from predict_service import run_inference_pipeline


def extract_text_from_file(
    file_bytes: bytes,
    filename: str = "upload",
    content_type: str = "application/octet-stream",
) -> tuple[str, Optional[dict]]:
    """Step 1: OCR only — returns plain extracted text + meta for enrichment."""
    ocr_result = PaddleOCRService.scan_image(
        file_bytes, filename=filename, content_type=content_type
    )
    if not ocr_result:
        raise RuntimeError(
            "OCR failed: cannot reach Paddle OCR on port 8001, or the OCR process "
            "crashed during scan. Restart OCR in a terminal and keep it open, then retry."
        )
    if ocr_result.get("error"):
        raise RuntimeError(f"OCR failed: {ocr_result.get('error')}")

    lines = ocr_result.get("ocr_lines") or []
    extracted = "\n".join(str(l) for l in lines if l).strip()
    if not extracted:
        extracted = (ocr_result.get("raw_text") or "").strip()

    if len(extracted) < 10:
        raise RuntimeError("OCR produced insufficient text.")

    meta = {
        "patient_name": ocr_result.get("patient_name"),
        "test_count": len(ocr_result.get("general_tests") or []),
        "source_filename": filename,
        "general_tests": ocr_result.get("general_tests") or [],
        "differential_counts": ocr_result.get("differential_counts") or [],
    }
    return extracted, meta


def run_medgemma_step(ocr_id: str) -> dict:
    """Step 2: MedGemma structured JSON extraction — requires valid ocr_id."""
    ocr_rec = pipeline_store.get_ocr_record(ocr_id)
    if not ocr_rec:
        raise ValueError(
            "Invalid or expired ocr_id. Run POST /ocr first; MedGemma cannot run without OCR."
        )

    extracted_text = ocr_rec["extracted_text"]
    mg = extract_structured_features_from_ocr(extracted_text)
    medgemma_id = pipeline_store.create_medgemma_record(
        ocr_id=ocr_id,
        structured_features=mg["structured_features"],
        raw_output=mg.get("raw_medgemma_output"),
        ocr_meta=ocr_rec.get("meta") or {},
        extraction_meta=mg,
    )
    return {
        "medgemma_id": medgemma_id,
        "ocr_id": ocr_id,
        "structured_features": mg["structured_features"],
        "extraction_mode": "structured_json",
    }


def run_predict_step(medgemma_id: str) -> dict:
    """Steps 3–8: validation → mapping → models → SHAP → progression."""
    mg_rec = pipeline_store.get_medgemma_record(medgemma_id)
    if not mg_rec:
        raise ValueError(
            "Invalid or expired medgemma_id. Run POST /medgemma after POST /ocr."
        )

    inference = run_inference_pipeline(mg_rec)
    return {
        "medgemma_id": medgemma_id,
        "ocr_id": mg_rec.get("ocr_id"),
        "inference": inference,
    }


def run_full_pipeline(
    file_bytes: bytes,
    filename: str = "upload",
    content_type: str = "application/octet-stream",
) -> dict:
    """Full chain in strict order."""
    extracted, meta = extract_text_from_file(file_bytes, filename, content_type)
    ocr_id = pipeline_store.create_ocr_record(extracted, meta)

    medgemma_out = run_medgemma_step(ocr_id)
    predict_out = run_predict_step(medgemma_out["medgemma_id"])
    inference = predict_out["inference"]

    return {
        "ocr_id": ocr_id,
        "extracted_text": extracted,
        "medgemma_id": medgemma_out["medgemma_id"],
        "structured_features": medgemma_out["structured_features"],
        "feature_validation": inference.get("feature_validation"),
        "mapped_features": inference.get("mapped_features"),
        "prediabetes_risk": inference.get("prediabetes_risk"),
        "complications_risk": inference.get("complications_risk"),
        "shap_explanation": inference.get("shap_explanation"),
        "progression_forecast": inference.get("progression_forecast"),
        "inference_status": inference.get("status"),
        "pipeline": [
            "ocr",
            "medgemma_structured_json",
            "feature_validation",
            "feature_mapping",
            "prediabetes_risk_model",
            "complications_model",
            "shap_explanation",
            "risk_progression_forecast",
        ],
    }
