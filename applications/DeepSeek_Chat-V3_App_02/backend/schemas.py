from pydantic import BaseModel, EmailStr
from datetime import datetime
from typing import Optional, List
from enum import Enum

class UserRole(str, Enum):
    ADMIN = "admin"
    MEDECIN = "medecin"
    PATIENT = "patient"

class UserBase(BaseModel):
    email: EmailStr
    full_name: str
    role: UserRole

class UserCreate(UserBase):
    password: str

class UserUpdate(BaseModel):
    full_name: Optional[str] = None
    email: Optional[EmailStr] = None
    password: Optional[str] = None

class UserResponse(UserBase):
    id: int
    is_active: bool
    created_at: datetime
    class Config:
        from_attributes = True

class Token(BaseModel):
    access_token: str
    token_type: str

class PatientBase(BaseModel):
    date_naissance: datetime
    adresse: str
    telephone: str
    allergies: Optional[str] = None

class PatientCreate(PatientBase):
    user_id: int

class PatientResponse(PatientBase):
    id: int
    user_id: int
    class Config:
        from_attributes = True

class DoctorBase(BaseModel):
    specialite: str
    telephone: str

class DoctorCreate(DoctorBase):
    user_id: int

class DoctorResponse(DoctorBase):
    id: int
    user_id: int
    class Config:
        from_attributes = True

class AppointmentBase(BaseModel):
    doctor_id: int
    date_heure: datetime
    motif: Optional[str] = None

class AppointmentCreate(AppointmentBase):
    patient_id: int

class AppointmentUpdate(BaseModel):
    date_heure: Optional[datetime] = None
    motif: Optional[str] = None
    statut: Optional[str] = None

class AppointmentResponse(AppointmentBase):
    id: int
    patient_id: int
    statut: str
    created_at: datetime
    class Config:
        from_attributes = True

class ConsultationBase(BaseModel):
    doctor_id: int
    date_consultation: datetime
    diagnostic: Optional[str] = None
    prescription: Optional[str] = None

class ConsultationCreate(ConsultationBase):
    patient_id: int

class ConsultationResponse(ConsultationBase):
    id: int
    patient_id: int
    created_at: datetime
    class Config:
        from_attributes = True
