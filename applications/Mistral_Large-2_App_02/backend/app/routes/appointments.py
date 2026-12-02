from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from ..models.appointment import Appointment
from ..models.patient import Patient
from ..models.doctor import Doctor
from .. import db
from datetime import datetime

appointments_bp = Blueprint('appointments', __name__)

@appointments_bp.route('/')
@login_required
def list_appointments():
    if current_user.role == 'admin':
        appointments = Appointment.query.all()
    elif current_user.role == 'doctor':
        doctor = Doctor.query.filter_by(user_id=current_user.id).first()
        appointments = Appointment.query.filter_by(doctor_id=doctor.id).all() if doctor else []
    else:
        patient = Patient.query.filter_by(user_id=current_user.id).first()
        appointments = Appointment.query.filter_by(patient_id=patient.id).all() if patient else []

    return render_template('appointments/list.html', appointments=appointments)

@appointments_bp.route('/create', methods=['GET', 'POST'])
@login_required
def create_appointment():
    if request.method == 'POST':
        patient_id = request.form['patient_id']
        doctor_id = request.form['doctor_id']
        date_str = request.form['date']
        reason = request.form.get('reason', '')

        try:
            date = datetime.strptime(date_str, '%Y-%m-%dT%H:%M')
        except ValueError:
            flash('Format de date invalide ! Utilisez YYYY-MM-DDTHH:MM')
            return redirect(url_for('appointments.create'))

        appointment = Appointment(
            patient_id=patient_id,
            doctor_id=doctor_id,
            user_id=current_user.id,
            date=date,
            reason=reason,
            status='scheduled'
        )
        db.session.add(appointment)
        db.session.commit()
        flash('Rendez-vous créé avec succès !')
        return redirect(url_for('appointments.list_appointments'))

    patients = Patient.query.all()
    doctors = Doctor.query.all()
    return render_template('appointments/create.html', patients=patients, doctors=doctors)

@appointments_bp.route('/<int:appointment_id>')
@login_required
def view_appointment(appointment_id):
    appointment = Appointment.query.get_or_404(appointment_id)
    return render_template('appointments/view.html', appointment=appointment)

@appointments_bp.route('/<int:appointment_id>/edit', methods=['GET', 'POST'])
@login_required
def edit_appointment(appointment_id):
    appointment = Appointment.query.get_or_404(appointment_id)

    if request.method == 'POST':
        appointment.date = datetime.strptime(request.form['date'], '%Y-%m-%dT%H:%M')
        appointment.reason = request.form.get('reason', '')
        appointment.notes = request.form.get('notes', '')
        db.session.commit()
        flash('Rendez-vous mis à jour !')
        return redirect(url_for('appointments.view_appointment', appointment_id=appointment.id))

    patients = Patient.query.all()
    doctors = Doctor.query.all()
    return render_template('appointments/edit.html', appointment=appointment, patients=patients, doctors=doctors)

@appointments_bp.route('/<int:appointment_id>/delete', methods=['POST'])
@login_required
def delete_appointment(appointment_id):
    appointment = Appointment.query.get_or_404(appointment_id)
    db.session.delete(appointment)
    db.session.commit()
    flash('Rendez-vous supprimé !')
    return redirect(url_for('appointments.list_appointments'))

@appointments_bp.route('/<int:appointment_id>/cancel', methods=['POST'])
@login_required
def cancel_appointment(appointment_id):
    appointment = Appointment.query.get_or_404(appointment_id)
    appointment.status = 'cancelled'
    db.session.commit()
    flash('Rendez-vous annulé !')
    return redirect(url_for('appointments.view_appointment', appointment_id=appointment.id))
