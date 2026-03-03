from pydantic import BaseModel, EmailStr
from typing import List, Optional
from enum import Enum

class PatientStatus(str, Enum):
    stable = "stable"
    follow_up = "follow-up"
    critical = "critical"

class Gender(str, Enum):
    Male = "Male"
    Female = "Female"
    Other = "Other"

class AppointmentStatus(str, Enum):
    scheduled = "scheduled"
    completed = "completed"
    cancelled = "cancelled"

class AppointmentType(str, Enum):
    new = "new"
    follow_up = "follow-up"
    surgery = "surgery"

# Vital Signs Schema (nested in Visit)
class VitalSigns(BaseModel):
    bloodPressure: str
    heartRate: int
    temperature: float
    respiratoryRate: int
    oxygenSaturation: int
    weight: float
    height: float
    recordedAt: str

# Patient Schemas
class PatientBase(BaseModel):
    id: str
    name: str
    age: int
    gender: Gender
    phone: str
    email: str
    insurance: Optional[str] = None
    status: PatientStatus
    assignedDoctorId: str
    lastVisit: str
    chronicDiseases: List[str] = []
    allergies: List[str] = []
    currentMedications: List[str] = []
    pastMedicalHistory: List[str] = []

class PatientCreate(PatientBase):
    pass

class Patient(PatientBase):
    class Config:
        from_attributes = True

# Appointment Schemas
class AppointmentBase(BaseModel):
    id: str
    patientId: str
    patientName: str
    date: str
    time: str
    type: AppointmentType
    status: AppointmentStatus
    checkInStatus: Optional[str] = None
    doctorId: str

class AppointmentCreate(AppointmentBase):
    pass

class Appointment(AppointmentBase):
    class Config:
        from_attributes = True

# Visit Schemas
class VisitBase(BaseModel):
    id: str
    patientId: str
    date: str
    type: str # 'new' | 'follow-up'
    chiefComplaint: str
    diagnosis: str
    icdCode: Optional[str] = None
    notes: str
    doctorId: str
    vitalSigns: VitalSigns

class VisitCreate(VisitBase):
    pass

class Visit(VisitBase):
    class Config:
        from_attributes = True

# Lab Report Schemas
class LabReportBase(BaseModel):
    id: str
    patientId: str
    type: str # 'lab' | 'imaging' | 'document'
    title: str
    date: str
    status: str # 'normal' | 'abnormal' | 'critical'
    results: Optional[str] = None
    attachmentUrl: Optional[str] = None

class LabReportCreate(LabReportBase):
    pass

class LabReport(LabReportBase):
    class Config:
        from_attributes = True

# Alert Schemas
class AlertBase(BaseModel):
    id: str
    type: str
    severity: str
    patientId: str
    patientName: str
    message: str
    date: str
    read: bool = False

class AlertCreate(AlertBase):
    pass

class Alert(AlertBase):
    class Config:
        from_attributes = True

from pydantic import field_validator
import datetime

# AI Notification Schemas
class AiNotificationBase(BaseModel):
    id: str
    patientName: str
    patientId: str
    findings: str
    risk: str
    level: str
    confidence: str
    action: str
    timestamp: Optional[str] = None

    @field_validator("timestamp", mode="before")
    @classmethod
    def serialize_timestamp(cls, v):
        if isinstance(v, datetime.datetime):
            return v.isoformat()
        return v
    
    class Config:
        from_attributes = True

class AiNotificationCreate(AiNotificationBase):
    pass

class AiNotification(AiNotificationBase):
    class Config:
        from_attributes = True
