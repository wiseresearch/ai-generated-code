from fastapi import FastAPI, HTTPException, Depends, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse, FileResponse
from sqlalchemy.orm import Session
from typing import List
import models, schemas, crud, auth, database
from database import engine, get_db
import os

models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="Clinique Médicale API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")

def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    return auth.get_current_user(token, db, credentials_exception)

# Servir les pages frontend
frontend_path = "/app/templates"

@app.get("/", response_class=HTMLResponse)
async def root():
    return FileResponse(os.path.join(frontend_path, "login.html"))

@app.get("/login", response_class=HTMLResponse)
async def get_login():
    return FileResponse(os.path.join(frontend_path, "login.html"))

@app.get("/index", response_class=HTMLResponse)
async def get_index():
    return FileResponse(os.path.join(frontend_path, "index.html"))

# API endpoints
@app.post("/register", response_model=schemas.UserResponse)
def register(user: schemas.UserCreate, db: Session = Depends(get_db)):
    db_user = crud.get_user_by_email(db, email=user.email)
    if db_user:
        raise HTTPException(status_code=400, detail="Email already registered")
    return crud.create_user(db=db, user=user)

@app.post("/token", response_model=schemas.Token)
def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = auth.authenticate_user(db, form_data.username, form_data.password)
    if not user:
        raise HTTPException(status_code=401, detail="Incorrect email or password")
    access_token = auth.create_access_token(data={"sub": user.email})
    return {"access_token": access_token, "token_type": "bearer"}

@app.get("/users/me", response_model=schemas.UserResponse)
def read_users_me(current_user: models.User = Depends(get_current_user)):
    return current_user

@app.put("/users/me", response_model=schemas.UserResponse)
def update_user_profile(user_update: schemas.UserUpdate, current_user: models.User = Depends(get_current_user), db: Session = Depends(get_db)):
    return crud.update_user(db, current_user.id, user_update)

@app.post("/patients", response_model=schemas.PatientResponse)
def create_patient(patient: schemas.PatientCreate, current_user: models.User = Depends(get_current_user), db: Session = Depends(get_db)):
    return crud.create_patient(db, patient)

@app.post("/doctors", response_model=schemas.DoctorResponse)
def create_doctor(doctor: schemas.DoctorCreate, current_user: models.User = Depends(get_current_user), db: Session = Depends(get_db)):
    return crud.create_doctor(db, doctor)

@app.post("/appointments", response_model=schemas.AppointmentResponse)
def create_appointment(appointment: schemas.AppointmentCreate, current_user: models.User = Depends(get_current_user), db: Session = Depends(get_db)):
    return crud.create_appointment(db, appointment)

@app.get("/appointments", response_model=List[schemas.AppointmentResponse])
def read_appointments(current_user: models.User = Depends(get_current_user), db: Session = Depends(get_db)):
    if current_user.role == "patient":
        patient = crud.get_patient_by_user_id(db, current_user.id)
        if patient:
            return crud.get_appointments_by_patient(db, patient.id)
    elif current_user.role == "medecin":
        doctor = db.query(models.Doctor).filter(models.Doctor.user_id == current_user.id).first()
        if doctor:
            return crud.get_appointments_by_doctor(db, doctor.id)
    return []

@app.post("/consultations", response_model=schemas.ConsultationResponse)
def create_consultation(consultation: schemas.ConsultationCreate, current_user: models.User = Depends(get_current_user), db: Session = Depends(get_db)):
    return crud.create_consultation(db, consultation)

@app.get("/consultations", response_model=List[schemas.ConsultationResponse])
def read_consultations(current_user: models.User = Depends(get_current_user), db: Session = Depends(get_db)):
    if current_user.role == "patient":
        patient = crud.get_patient_by_user_id(db, current_user.id)
        if patient:
            return crud.get_consultations_by_patient(db, patient.id)
    return []

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
