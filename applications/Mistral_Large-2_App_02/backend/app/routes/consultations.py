from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from ..models.consultation import Consultation
from ..models.appointment import Appointment
from ..models.patient import Patient
from ..models.doctor import Doctor
from .. import db
from datetime import datetime

consultations_bp = Blueprint('consultations', __name__)

@consultations_bp.route('/')
@login_required
def list_consultations():
    if current_user.role == 'admin':
        consultations = Consultation.query.all()
    elif current_user.role == 'doctor':
        doctor = Doctor.query.filter_by(user_id=current_user.id).first()
        consultations = Consultation.query.filter_by(doctor_id=doctor.id).all() if doctor else []
    else:
        patient = Patient.query.filter_by(user_id=current_user.id).first()
        consultations = Consultation.query.filter_by(patient_id=patient.id).all() if patient else []

    return render_template('consultations/list.html', consultations=consultations)

@consultations_bp.route('/appointment/<int:appointment_id>/create', methods=['GET', 'POST'])
@login_required
def create_consultation(appointment_id):
    appointment = Appointment.query.get_or_404(appointment_id)

    if current_user.role != 'doctor':
        flash('Seuls les médecins peuvent créer des consultations !')
        return redirect(url_for('consultations.list_consultations'))

    if request.method == 'POST':
        consultation = Consultation(
            appointment_id=appointment_id,
            patient_id=appointment.patient_id,
            doctor_id=appointment.doctor_id,
            user_id=current_user.id,
            symptoms=request.form.get('symptoms', ''),
            diagnosis=request.form.get('diagnosis', ''),
            treatment=request.form.get('treatment', ''),
            prescription=request.form.get('prescription', ''),
            notes=request.form.get('notes', ''),
            temperature=float(request.form.get('temperature', 0)),
            blood_pressure=request.form.get('blood_pressure', ''),
            pulse=int(request.form.get('pulse', 0)),
            follow_up_date=datetime.strptime(request.form.get('follow_up_date'), '%Y-%m-%d') if request.form.get('follow_up_date') else None,
            status='completed'
        )
        db.session.add(consultation)
        appointment.status = 'completed'
        db.session.commit()
        flash('Consultation créée avec succès !')
        return redirect(url_for('consultations.list_consultations'))

    return render_template('consultations/create.html', appointment=appointment)

@consultations_bp.route('/<int:consultation_id>')
@login_required
def view_consultation(consultation_id):
    consultation = Consultation.query.get_or_404(consultation_id)
    return render_template('consultations/view.html', consultation=consultation)

@consultations_bp.route('/<int:consultation_id>/edit', methods=['GET', 'POST'])
@login_required
def edit_consultation(consultation_id):
    consultation = Consultation.query.get_or_404(consultation_id)

    if request.method == 'POST':
        consultation.symptoms = request.form.get('symptoms', '')
        consultation.diagnosis = request.form.get('diagnosis', '')
        consultation.treatment = request.form.get('treatment', '')
        consultation.prescription = request.form.get('prescription', '')
        consultation.notes = request.form.get('notes', '')
        consultation.temperature = float(request.form.get('temperature', 0))
        consultation.blood_pressure = request.form.get('blood_pressure', '')
        consultation.pulse = int(request.form.get('pulse', 0))
        consultation.follow_up_date = datetime.strptime(request.form.get('follow_up_date'), '%Y-%m-%d') if request.form.get('follow_up_date') else None
        db.session.commit()
        flash('Consultation mise à jour !')
        return redirect(url_for('consultations.view_consultation', consultation_id=consultation.id))

    return render_template('consultations/edit.html', consultation=consultation)
