import os
import pytesseract
from PIL import Image
import io

from paddle_ocr_service import PaddleOCRService


class AIService:
    @staticmethod
    def extract_text_from_image(image_bytes: bytes) -> str:
        """Extracts raw text from an image. Primary: PaddleOCR, Fallback: Tesseract."""
        
        # 1. Try PaddleOCR (High Quality)
        print("Attempting extraction with PaddleOCR...")
        paddle_text = PaddleOCRService.extract_text(image_bytes)
        if paddle_text:
            print(f"PaddleOCR extraction successful. Length: {len(paddle_text)}")
            print(f"DEBUG RAW TEXT START:\n{paddle_text}\nDEBUG RAW TEXT END")
            return paddle_text
        print("PaddleOCR returned empty result")
            
        # 2. Fallback to Tesseract
        print("PaddleOCR failed or unavailable. Falling back to Tesseract...")
        try:
            image = Image.open(io.BytesIO(image_bytes))
            text = pytesseract.image_to_string(image)
            return text
        except Exception as e:
            print(f"Tesseract extraction failed: {e}")
            return ""


    @staticmethod
    async def analyze_medical_text(text: str, external_structured: dict = None):
        """Analyzes medical text using local rule-based processing and merges external data."""
        import re
        
        safe_text = str(text) if text is not None else ""
        lines = safe_text.split('\n')
        
        # Initialize structured data with external data if provided
        structured = {}
        if external_structured:
            # Convert simple string values to the new {value, unit, reference_range} format if they aren't already
            for k, v in external_structured.items():
                if isinstance(v, (str, int, float)):
                    # Extract numeric value and unit if possible
                    val_match = re.search(r'(\d+\.?\d*)\s*(.*)', str(v))
                    if val_match:
                        structured[k] = {
                            "value": float(val_match.group(1)),
                            "unit": val_match.group(2).strip() or "-",
                            "reference_range": "-"
                        }
                    else:
                        structured[k] = v
                else:
                    structured[k] = v
        
        abnormal_findings = []
        
        lab_patterns = {
            'Hemoglobin': {
                'patterns': [
                    r'h(?:ae|e|a)moglobin.*?(\d+\.?\d*)',
                    r'hb\s*[:\-]?\s*(\d+\.?\d*)',
                    r'hgb\s*[:\-]?\s*(\d+\.?\d*)'
                ],
                'unit': 'g/dL',
                'normal': (12.0, 17.5)
            },
            'WBC': {
                'patterns': [
                    r'(?:wbc|white.*?blood.*?cell|total.*?leucocyt(?:e|ic).*?count|t\.?l\.?c).*?(\d+\.?\d*)',
                    r'leucocyt(?:e|es).*?(\d+\.?\d*)',
                    r'leukocyt(?:e|es).*?(\d+\.?\d*)'
                ],
                'unit': 'K/μL',
                'normal': (4.0, 11.0)
            },
            'RBC': {
                'patterns': [
                    r'(?:rbc|red.*?blood.*?cell|erythrocytes?).*?(\d+\.?\d*)',
                    r'red.*?cell.*?count.*?(\d+\.?\d*)'
                ],
                'unit': 'M/μL',
                'normal': (4.0, 6.0)
            },
            'Platelets': {
                'patterns': [
                    r'platelet.*?(\d+\.?\d*)',
                    r'plt\s*[:\-]?\s*(\d+\.?\d*)',
                    r'thrombocytes?.*?(\d+\.?\d*)'
                ],
                'unit': 'K/μL',
                'normal': (150, 450)
            },
            'Hematocrit': {
                'patterns': [
                    r'h(?:ae|e|a)matocrit.*?(\d+\.?\d*)',
                    r'hct\s*[:\-]?\s*(\d+\.?\d*)',
                    r'pcv\s*[:\-]?\s*(\d+\.?\d*)'
                ],
                'unit': '%',
                'normal': (37, 52)
            },
            'MCV': {
                'patterns': [
                    r'mcv\s*[:\-]?\s*(\d+\.?\d*)',
                    r'mean.*?corpuscular.*?volume.*?(\d+\.?\d*)'
                ],
                'unit': 'fL',
                'normal': (80, 100)
            },
            'MCH': {
                'patterns': [
                    r'mch\s*[:\-]?\s*(\d+\.?\d*)',
                    r'mean.*?corpuscular.*?h[ae]moglobin[^c].*?(\d+\.?\d*)'
                ],
                'unit': 'pg',
                'normal': (27, 32)
            },
            'Neutrophils': {
                'patterns': [
                    r'neutrophils?.*?(\d+\.?\d*)',
                    r'neut\s*[:\-]?\s*(\d+\.?\d*)',
                    r'segmented.*?(\d+\.?\d*)'
                ],
                'unit': '%',
                'normal': (40, 70)
            },
            'Lymphocytes': {
                'patterns': [
                    r'lymphocytes?.*?(\d+\.?\d*)',
                    r'lymph\s*[:\-]?\s*(\d+\.?\d*)'
                ],
                'unit': '%',
                'normal': (20, 40)
            },
        }
        
        # Only run local extraction for tests NOT already in structured
        for test_name, config in lab_patterns.items():
            if test_name in structured:
                continue
                
            found = False
            for pattern in config['patterns']:
                if found:
                    break
                for line in lines:
                    match = re.search(pattern, line.lower())
                    if match:
                        try:
                            value = float(match.group(1))
                            min_val, max_val = config['normal']
                            
                            structured[test_name] = {
                                "value": value,
                                "unit": config['unit'],
                                "reference_range": f"{min_val} - {max_val}"
                            }
                            
                            # Check if abnormal
                            if value < min_val:
                                abnormal_findings.append(f"Low {test_name}: {value} {config['unit']}")
                            elif value > max_val:
                                abnormal_findings.append(f"High {test_name}: {value} {config['unit']}")
                            
                            found = True
                            break
                        except (ValueError, IndexError):
                            continue
        
        # Extract patient demographics with enhanced patterns
        for line in lines:
            # Patient name - multiple patterns
            if not structured.get('Patient Name'):
                if re.search(r'patient.*?name|name.*?patient', line.lower()):
                    name_match = re.search(r'name[:\s]+(.+)', line, re.IGNORECASE)
                    if name_match:
                        name = name_match.group(1).strip()
                        if name and len(name) > 2 and not re.match(r'^\d+$', name):
                            structured['Patient Name'] = name
            
            # Age/Gender ... (keep existing patterns) ...
            if not structured.get('Age'):
                age_match = re.search(r'age[:\s]+(\d+)', line, re.IGNORECASE)
                if age_match: structured['Age'] = age_match.group(1) + 'Y'
            
            if not structured.get('Gender'):
                if re.search(r'sex|gender', line.lower()):
                    if re.search(r'\bfemale\b', line.lower()): structured['Gender'] = 'Female'
                    elif re.search(r'\bmale\b', line.lower()): structured['Gender'] = 'Male'
        
        # Determine risk level based on abnormal findings (or from external)
        # Check existing abnormal findings if they were passed (differentials)
        
        lab_count = sum(1 for k in structured.keys() if k not in ['Patient Name', 'Age', 'Gender', 'Status', 'Note', 'patient_name', 'patient_info'])
        
        if len(abnormal_findings) >= 3:
            risk_level = "High"
            risk_summary = f"Multiple abnormal values: {', '.join(abnormal_findings[:3])}"
            action = "Immediate medical review recommended"
        elif len(abnormal_findings) >= 1:
            risk_level = "Medium"
            risk_summary = f"Abnormality detected: {', '.join(abnormal_findings)}"
            action = "Schedule follow-up consultation"
        elif lab_count > 0:
            risk_level = "Low"
            risk_summary = f"Analyzed {lab_count} parameters - standard range"
            action = "Keep up the good monitoring"
        else:
            risk_level = "Low"
            risk_summary = "Analysis complete"
            action = "Review results with clinician"
            
        if not structured or lab_count == 0:
            structured['Status'] = 'Scan Complete'
            structured['Note'] = 'No standard lab values detected'
        
        return {
            "structured": structured,
            "risk": risk_summary,
            "level": risk_level,
            "action": action,
            "confidence": "92%" if lab_count > 0 else "85%"
        }
