from fastapi import FastAPI, File, UploadFile, Depends, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from typing import List
import crud, models, schemas
from database import SessionLocal, engine
import logging
from ai_service import AIService
from paddle_ocr_service import PaddleOCRService
import datetime
import uuid

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Create tables
try:
    print("Connecting to database...")
    models.Base.metadata.create_all(bind=engine)
    print("Database tables verified/created successfully.")
except Exception as e:
    print(f"Warning: Database connection failed: {e}")
    print("PostgreSQL endpoints will not work, but OCR/AI Assistant is still available.")

app = FastAPI(title="Doctor System API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.middleware("http")
async def log_requests(request: Request, call_next):
    import time
    start_time = time.time()
    try:
        response = await call_next(request)
        process_time = time.time() - start_time
        with open("request_log.txt", "a") as f:
            f.write(f"{datetime.datetime.now()} - {request.method} {request.url.path} - {response.status_code} - {process_time:.4f}s\n")
        return response
    except Exception as e:
        import traceback
        with open("request_log.txt", "a") as f:
            f.write(f"{datetime.datetime.now()} - ERROR - {request.method} {request.url.path} - {str(e)}\n")
            f.write(traceback.format_exc() + "\n")
        raise e

@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.error(f"Global error caught: {exc}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={"message": "Internal Server Error", "detail": str(exc)},
    )

# Dependency
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.get("/")
def read_root():
    return {"message": "Welcome to the Doctor System API"}

# Patients
@app.post("/patients/", response_model=schemas.Patient)
def create_patient(patient: schemas.PatientCreate, db: Session = Depends(get_db)):
    db_patient = crud.get_patient(db, patient_id=patient.id)
    if db_patient:
        raise HTTPException(status_code=400, detail="Patient already registered")
    return crud.create_patient(db=db, patient=patient)

@app.get("/patients/", response_model=List[schemas.Patient])
def read_patients(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return crud.get_patients(db, skip=skip, limit=limit)

@app.get("/patients/{patient_id}", response_model=schemas.Patient)
def read_patient(patient_id: str, db: Session = Depends(get_db)):
    db_patient = crud.get_patient(db, patient_id=patient_id)
    if db_patient is None:
        raise HTTPException(status_code=404, detail="Patient not found")
    return db_patient

# Appointments
@app.get("/appointments/", response_model=List[schemas.Appointment])
def read_appointments(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return crud.get_appointments(db, skip=skip, limit=limit)

@app.post("/appointments/", response_model=schemas.Appointment)
def create_appointment(appointment: schemas.AppointmentCreate, db: Session = Depends(get_db)):
    return crud.create_appointment(db=db, appointment=appointment)

# Visits
@app.get("/visits/", response_model=List[schemas.Visit])
def read_visits(patient_id: str = None, skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return crud.get_visits(db, patient_id=patient_id, skip=skip, limit=limit)

@app.post("/visits/", response_model=schemas.Visit)
def create_visit(visit: schemas.VisitCreate, db: Session = Depends(get_db)):
    return crud.create_visit(db=db, visit=visit)

# Lab Reports
@app.get("/lab-reports/", response_model=List[schemas.LabReport])
def read_lab_reports(patient_id: str = None, skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return crud.get_lab_reports(db, patient_id=patient_id, skip=skip, limit=limit)

@app.post("/lab-reports/", response_model=schemas.LabReport)
def create_lab_report(report: schemas.LabReportCreate, db: Session = Depends(get_db)):
    return crud.create_lab_report(db=db, report=report)

# Alerts
@app.get("/alerts/", response_model=List[schemas.Alert])
def read_alerts(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return crud.get_alerts(db, skip=skip, limit=limit)

@app.post("/alerts/", response_model=schemas.Alert)
def create_alert(alert: schemas.AlertCreate, db: Session = Depends(get_db)):
    return crud.create_alert(db=db, alert=alert)

# AI Notifications
@app.get("/ai-notifications/", response_model=List[schemas.AiNotification])
def read_ai_notifications(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return crud.get_ai_notifications(db, skip=skip, limit=limit)

# OCR & AI Assistant Features
@app.post("/ocr/scan")
async def scan_document(file: UploadFile = File(...), db: Session = Depends(get_db)):
    """Receives an image, performs OCR, and analyzes it with DeepSeek AI."""
    try:
        image_bytes = await file.read()
        
        # 1. Extract data with OCR backend (full response)
        ocr_result = PaddleOCRService.get_ocr_data(image_bytes)
        
        raw_text = ""
        external_structured = {}
        
        if ocr_result:
            raw_text = "\n".join(ocr_result.get("ocr_lines", []))
            external_structured = ocr_result.get("structured", {})
            # Merge with general_tests if they exist (sometimes OCR service separates them)
            if "general_tests" in ocr_result:
                for test in ocr_result["general_tests"]:
                    name = test.get("name")
                    if name:
                        external_structured[name] = {
                            "value": test.get("value"),
                            "unit": test.get("unit"),
                            "reference_range": test.get("reference_range", "-")
                        }
        
        # Fallback to Tesseract ONLY if PaddleOCR was completely unavailable
        if not raw_text:
            raw_text = AIService.extract_text_from_image(image_bytes)
            
        # 2. Analyze with smarter logic, passing external structured data
        analysis = await AIService.analyze_medical_text(raw_text, external_structured)
        
        # 3. Persistence: Save to database
        try:
            structured_data = analysis.get("structured", {})
            if isinstance(structured_data, dict):
                findings_str = ", ".join([f"{k}: {v}" for k, v in structured_data.items()])
            else:
                findings_str = str(structured_data)
                
            notification_data = schemas.AiNotificationCreate(
                id=f"notif-{uuid.uuid4().hex[:8]}",
                patientName=structured_data.get("Patient Name", "Unknown Patient"),
                patientId="P-9921",
                findings=findings_str,
                risk=str(analysis.get("risk", "Unknown")),
                level=str(analysis.get("level", "Low")),
                confidence=str(analysis.get("confidence", "0%")),
                action=str(analysis.get("action", "Review manually"))
            )
            crud.create_ai_notification(db, notification_data)
            analysis["notificationId"] = notification_data.id
        except Exception as save_error:
            logger.warning(f"Failed to save notification: {save_error}")
            # Still return analysis even if saving fails
        
        # 4. Add raw text to the response
        analysis["rawText"] = raw_text.split("\n") if isinstance(raw_text, str) else []
        
        return analysis
    except Exception as e:
        import traceback
        with open("last_error.txt", "w") as f:
            f.write(traceback.format_exc())
        logger.error(f"Scan error: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"OCR or Analysis failed: {str(e)}")
