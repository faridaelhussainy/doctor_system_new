from sqlalchemy import Column, Integer, String, Float, Boolean, ForeignKey, DateTime, JSON, Enum as SQLEnum
from sqlalchemy.orm import relationship
from database import Base
import datetime
import enum

class PatientStatus(str, enum.Enum):
    stable = "stable"
    follow_up = "follow-up"
    critical = "critical"

class Gender(str, enum.Enum):
    Male = "Male"
    Female = "Female"
    Other = "Other"

class AppointmentStatus(str, enum.Enum):
    scheduled = "scheduled"
    completed = "completed"
    cancelled = "cancelled"

class Patient(Base):
    __tablename__ = "patients"

    id = Column(String, primary_key=True, index=True)
    name = Column(String, index=True)
    age = Column(Integer)
    gender = Column(SQLEnum(Gender))
    phone = Column(String)
    email = Column(String)
    insurance = Column(String, nullable=True)
    status = Column(SQLEnum(PatientStatus))
    assignedDoctorId = Column(String)
    lastVisit = Column(String) # Storing as string to match frontend '2024-05-15'
    chronicDiseases = Column(JSON, default=[])
    allergies = Column(JSON, default=[])
    currentMedications = Column(JSON, default=[])
    pastMedicalHistory = Column(JSON, default=[])

    appointments = relationship("Appointment", back_populates="patient")
    visits = relationship("Visit", back_populates="patient")
    reports = relationship("LabReport", back_populates="patient")
    alerts = relationship("Alert", back_populates="patient")

class Appointment(Base):
    __tablename__ = "appointments"

    id = Column(String, primary_key=True, index=True)
    patientId = Column(String, ForeignKey("patients.id"))
    patientName = Column(String)
    date = Column(String)
    time = Column(String)
    type = Column(String)
    status = Column(SQLEnum(AppointmentStatus))
    checkInStatus = Column(String, nullable=True)
    doctorId = Column(String)

    patient = relationship("Patient", back_populates="appointments")

class Visit(Base):
    __tablename__ = "visits"

    id = Column(String, primary_key=True, index=True)
    patientId = Column(String, ForeignKey("patients.id"))
    date = Column(String)
    type = Column(String)
    chiefComplaint = Column(String)
    diagnosis = Column(String)
    icdCode = Column(String, nullable=True)
    notes = Column(String)
    doctorId = Column(String)
    vitalSigns = Column(JSON) # Store as JSON {bloodPressure, heartRate, etc.}

    patient = relationship("Patient", back_populates="visits")

class LabReport(Base):
    __tablename__ = "lab_reports"

    id = Column(String, primary_key=True, index=True)
    patientId = Column(String, ForeignKey("patients.id"))
    type = Column(String) # lab, imaging, document
    title = Column(String)
    date = Column(String)
    status = Column(String) # normal, abnormal, critical
    results = Column(String, nullable=True)
    attachmentUrl = Column(String, nullable=True)

    patient = relationship("Patient", back_populates="reports")

class Alert(Base):
    __tablename__ = "alerts"

    id = Column(String, primary_key=True, index=True)
    type = Column(String) # lab, follow-up, risk, general
    severity = Column(String) # low, medium, high, critical
    patientId = Column(String, ForeignKey("patients.id"))
    patientName = Column(String)
    message = Column(String)
    date = Column(String)
    read = Column(Boolean, default=False)

    patient = relationship("Patient", back_populates="alerts")

class AiNotification(Base):
    __tablename__ = "ai_notifications"

    id = Column(String, primary_key=True, index=True)
    patientName = Column(String)
    patientId = Column(String)
    findings = Column(String)
    risk = Column(String)
    level = Column(String) # High, Medium, Low
    confidence = Column(String)
    action = Column(String)
    timestamp = Column(DateTime, default=datetime.datetime.utcnow)

    # Optional patient relationship if patientId is valid
    patient_id_fk = Column(String, ForeignKey("patients.id"), nullable=True)
