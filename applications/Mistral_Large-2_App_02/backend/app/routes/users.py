from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from ..models.user import User
from ..models.patient import Patient
from ..models.doctor import Doctor
from ..models.appointment import Appointment
from .. import db

users_bp = Blueprint('users', __name__)

@users_bp.route('/dashboard')
@login_required
def dashboard():
    if current_user.role == 'admin':
        patients = Patient.query.all()
        doctors = Doctor.query.all()
        appointments = Appointment.query.all()
        return render_template('dashboard/admin.html',
                              patients=patients,
                              doctors=doctors,
                              appointments=appointments)
    elif current_user.role == 'doctor':
        doctor = Doctor.query.filter_by(user_id=current_user.id).first()
        appointments = Appointment.query.filter_by(doctor_id=doctor.id).all() if doctor else []
        return render_template('dashboard/doctor.html', appointments=appointments)
    else:
        patient = Patient.query.filter_by(user_id=current_user.id).first()
        appointments = Appointment.query.filter_by(patient_id=patient.id).all() if patient else []
        return render_template('dashboard/patient.html', appointments=appointments)

@users_bp.route('/profile')
@login_required
def profile():
    return render_template('users/profile.html', user=current_user)
