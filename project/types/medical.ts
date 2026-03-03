export type PatientStatus = 'stable' | 'follow-up' | 'critical';

export type UserRole = 'doctor' | 'nurse' | 'admin';

export interface Patient {
  id: string;
  name: string;
  age: number;
  gender: 'Male' | 'Female' | 'Other';
  phone: string;
  email: string;
  insurance?: string;
  status: PatientStatus;
  assignedDoctorId: string;
  lastVisit: string;
  chronicDiseases: string[];
  allergies: string[];
  currentMedications: string[];
  pastMedicalHistory: string[];
}

export interface VitalSigns {
  bloodPressure: string;
  heartRate: number;
  temperature: number;
  respiratoryRate: number;
  oxygenSaturation: number;
  weight: number;
  height: number;
  recordedAt: string;
}

export interface Visit {
  id: string;
  patientId: string;
  date: string;
  type: 'new' | 'follow-up';
  chiefComplaint: string;
  diagnosis: string;
  icdCode?: string;
  notes: string;
  doctorId: string;
  vitalSigns: VitalSigns;
}

export interface LabReport {
  id: string;
  patientId: string;
  type: 'lab' | 'imaging' | 'document';
  title: string;
  date: string;
  status: 'normal' | 'abnormal' | 'critical';
  results?: string;
  attachmentUrl?: string;
}

/** One numeric lab value at a point in time — for trend graphs */
export interface LabValuePoint {
  patientId: string;
  metric: string;
  value: number;
  unit: string;
  date: string;
}

export interface Appointment {
  id: string;
  patientId: string;
  patientName: string;
  date: string;
  time: string;
  type: 'new' | 'follow-up' | 'surgery';
  status: 'scheduled' | 'completed' | 'cancelled';
  checkInStatus?: 'waiting' | 'in-progress' | 'completed';
  doctorId: string;
}

export interface Alert {
  id: string;
  type: 'lab' | 'follow-up' | 'risk' | 'general';
  severity: 'low' | 'medium' | 'high' | 'critical';
  patientId: string;
  patientName: string;
  message: string;
  date: string;
  read: boolean;
}
