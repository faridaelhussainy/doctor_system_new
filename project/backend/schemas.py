from pydantic import BaseModel, EmailStr, field_validator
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
    consultationFee: float = 0.0
    amountPaid: float = 0.0
    paymentStatus: str = "pending"
    currency: str = "EGP"

class AppointmentCreate(AppointmentBase):
    pass

class Appointment(AppointmentBase):
    class Config:
        from_attributes = True


class AppointmentFinancePatch(BaseModel):
    consultationFee: Optional[float] = None
    amountPaid: Optional[float] = None
    paymentStatus: Optional[str] = None
    currency: Optional[str] = None


class AppointmentExpenseCreate(BaseModel):
    description: str
    amount: float
    category: Optional[str] = "other"


class AppointmentExpense(BaseModel):
    id: str
    appointmentId: str
    description: str
    amount: float
    category: Optional[str] = None

    class Config:
        from_attributes = True


class PatientFinanceAppointmentRow(BaseModel):
    appointment: Appointment
    expenses: List[AppointmentExpense]
    expensesTotal: float
    grandTotal: float
    balanceDue: float


class PatientFinanceSummary(BaseModel):
    patientId: str
    patientName: str
    currency: str
    totalConsultationFees: float
    totalExpenses: float
    totalPaid: float
    totalDue: float
    appointments: List[PatientFinanceAppointmentRow]


class FinanceOverviewRow(BaseModel):
    appointmentId: str
    patientId: str
    patientName: str
    date: str
    time: str
    doctorId: str
    consultationFee: float
    amountPaid: float
    expensesTotal: float
    balanceDue: float
    paymentStatus: str
    currency: str


class FinanceOverview(BaseModel):
    currency: str
    totalCollected: float
    totalOutstanding: float
    appointmentCount: int
    revenueToday: float
    revenueWeek: float
    revenueMonth: float
    rows: List[FinanceOverviewRow]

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


class PrescriptionBase(BaseModel):
    id: str
    patientId: str
    doctorId: Optional[str] = None
    doctorName: Optional[str] = None
    bodyText: str
    transcriptText: Optional[str] = None
    medications: List[str] = []
    notes: Optional[str] = None
    instructions: Optional[str] = None
    createdAt: Optional[str] = None

    @field_validator("createdAt", mode="before")
    @classmethod
    def serialize_created_at(cls, v):
        if hasattr(v, "isoformat"):
            return v.isoformat()
        return v

    class Config:
        from_attributes = True


class PrescriptionCreate(BaseModel):
    doctorId: Optional[str] = None
    doctorName: Optional[str] = None
    bodyText: str
    transcriptText: Optional[str] = None
    medications: List[str] = []
    notes: Optional[str] = None
    instructions: Optional[str] = None


class Prescription(PrescriptionBase):
    pass


class SpeechTranscriptionResult(BaseModel):
    transcript: str
    medications: List[str] = []
    notes: str = ""
    instructions: str = ""
    formattedText: str


class ConsultationStructuredReport(BaseModel):
    chief_complaint: str = ""
    symptoms: List[str] = []
    duration: str = ""
    medical_history: List[str] = []
    medications: List[str] = []
    doctor_notes: str = ""
    impression: str = ""


class ConsultationTranscriptionResult(BaseModel):
    transcript: str
    report: ConsultationStructuredReport
    highlighted_keywords: List[str] = []


class ConsultationReportCreate(BaseModel):
    doctorId: Optional[str] = None
    doctorName: Optional[str] = None
    transcript: str
    report: ConsultationStructuredReport


class ConsultationReportRead(BaseModel):
    id: str
    patientId: str
    doctorId: Optional[str] = None
    doctorName: Optional[str] = None
    transcript: Optional[str] = None
    report: ConsultationStructuredReport
    createdAt: Optional[str] = None

    @field_validator("createdAt", mode="before")
    @classmethod
    def serialize_created_at_consult(cls, v):
        if hasattr(v, "isoformat"):
            return v.isoformat()
        return v

    @field_validator("report", mode="before")
    @classmethod
    def load_report_json(cls, v):
        if isinstance(v, dict):
            return v
        return {}

    class Config:
        from_attributes = True


class MedicalReportTestLineRead(BaseModel):
    id: str
    extractionId: str
    lineIndex: int
    testName: str
    valueText: Optional[str] = None
    valueNumeric: Optional[float] = None
    unit: Optional[str] = None
    referenceRangeText: Optional[str] = None
    refLow: Optional[float] = None
    refHigh: Optional[float] = None
    statusFlag: Optional[str] = None
    sectionName: Optional[str] = None
    rawLineContext: Optional[str] = None

    class Config:
        from_attributes = True


class MedicalReportExtractionRead(BaseModel):
    id: str
    patientId: Optional[str] = None
    patientNameExtracted: Optional[str] = None
    patientMatchScore: Optional[float] = None
    sourceFilename: Optional[str] = None
    sourceMime: str = "application/octet-stream"
    rawTextFull: Optional[str] = None
    structuredJson: Optional[dict] = None
    ocrQualityScore: Optional[float] = None
    reportDate: Optional[str] = None
    facilityName: Optional[str] = None
    additionalNotes: Optional[str] = None
    extractionVersion: str = "1.0"
    createdAt: Optional[str] = None
    test_lines: List[MedicalReportTestLineRead] = []

    class Config:
        from_attributes = True

    @field_validator("createdAt", mode="before")
    @classmethod
    def serialize_created(cls, v):
        if hasattr(v, "isoformat"):
            return v.isoformat()
        return v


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
