from sqlalchemy.orm import Session
import models, schemas
from fastapi.encoders import jsonable_encoder

# Patient CRUD
def get_patient(db: Session, patient_id: str):
    return db.query(models.Patient).filter(models.Patient.id == patient_id).first()

def get_patients(db: Session, skip: int = 0, limit: int = 100):
    return db.query(models.Patient).offset(skip).limit(limit).all()

def create_patient(db: Session, patient: schemas.PatientCreate):
    db_patient = models.Patient(**patient.model_dump())
    db.add(db_patient)
    db.commit()
    db.refresh(db_patient)
    return db_patient

# Appointment CRUD
def get_appointments(db: Session, skip: int = 0, limit: int = 100):
    return db.query(models.Appointment).offset(skip).limit(limit).all()

def create_appointment(db: Session, appointment: schemas.AppointmentCreate):
    db_appointment = models.Appointment(**appointment.model_dump())
    db.add(db_appointment)
    db.commit()
    db.refresh(db_appointment)
    return db_appointment

# Visit CRUD
def get_visits(db: Session, patient_id: str = None, skip: int = 0, limit: int = 100):
    query = db.query(models.Visit)
    if patient_id:
        query = query.filter(models.Visit.patientId == patient_id)
    return query.offset(skip).limit(limit).all()

def create_visit(db: Session, visit: schemas.VisitCreate):
    # vitalSigns is nested, models expects JSON, Pydantic model_dump handles it
    db_visit = models.Visit(**visit.model_dump())
    db.add(db_visit)
    db.commit()
    db.refresh(db_visit)
    return db_visit

# Lab Report CRUD
def get_lab_reports(db: Session, patient_id: str = None, skip: int = 0, limit: int = 100):
    query = db.query(models.LabReport)
    if patient_id:
        query = query.filter(models.LabReport.patientId == patient_id)
    return query.offset(skip).limit(limit).all()

def create_lab_report(db: Session, report: schemas.LabReportCreate):
    db_report = models.LabReport(**report.model_dump())
    db.add(db_report)
    db.commit()
    db.refresh(db_report)
    return db_report

# Alert CRUD
def get_alerts(db: Session, skip: int = 0, limit: int = 100):
    return db.query(models.Alert).offset(skip).limit(limit).all()

def create_alert(db: Session, alert: schemas.AlertCreate):
    db_alert = models.Alert(**alert.model_dump())
    db.add(db_alert)
    db.commit()
    db.refresh(db_alert)
    return db_alert

# AI Notification CRUD
def get_ai_notifications(db: Session, skip: int = 0, limit: int = 100):
    return db.query(models.AiNotification).order_by(models.AiNotification.timestamp.desc()).offset(skip).limit(limit).all()

def create_ai_notification(db: Session, notification: schemas.AiNotificationCreate):
    db_notification = models.AiNotification(**notification.model_dump())
    db.add(db_notification)
    db.commit()
    db.refresh(db_notification)
    return db_notification
