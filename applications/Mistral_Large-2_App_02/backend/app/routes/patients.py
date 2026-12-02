from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from ..models.patient import Patient
from ..models.user import User
from ..models.appointment import Appointment
from .. import db

patients_bp = Blueprint('patients', __name__)

@patients_bp.route('/')
@login_required
def list_patients():
    if current_user.role != 'admin':
        flash('Accès interdit !')
        return redirect(url_for('users.dashboard'))

    patients = Patient.query.all()
    return render_template('patients/list.html', patients=patients)

@patients_bp.route('/<int:patient_id>')
@login_required
def view_patient(patient_id):
    patient = Patient.query.get_or_404(patient_id)
    appointments = Appointment.query.filter_by(patient_id=patient.id).all()
    return render_template('patients/view.html', patient=patient, appointments=appointments)

@patients_bp.route('/create', methods=['GET', 'POST'])
@login_required
def create_patient():
    if current_user.role != 'admin':
        flash('Accès interdit !')
        return redirect(url_for('users.dashboard'))

    if request.method == 'POST':
        username = request.form['username']
        email = request.form['email']
        password = request.form['password']
        first_name = request.form['first_name']
        last_name = request.form['last_name']

        user = User(
            username=username,
            email=email,
            first_name=first_name,
            last_name=last_name,
            role='patient'
        )
        user.set_password(password)
        db.session.add(user)
        db.session.commit()

        patient = Patient(
            user_id=user.id,
            blood_type=request.form.get('blood_type'),
            allergies=request.form.get('allergies'),
            medical_history=request.form.get('medical_history'),
            insurance_number=request.form.get('insurance_number'),
            emergency_contact=request.form.get('emergency_contact')
        )
        db.session.add(patient)
        db.session.commit()

        flash('Patient créé avec succès !')
        return redirect(url_for('patients.list_patients'))

    return render_template('patients/create.html')

@patients_bp.route('/<int:patient_id>/edit', methods=['GET', 'POST'])
@login_required
def edit_patient(patient_id):
    patient = Patient.query.get_or_404(patient_id)

    if request.method == 'POST':
        patient.blood_type = request.form.get('blood_type')
        patient.allergies = request.form.get('allergies')
        patient.medical_history = request.form.get('medical_history')
        patient.insurance_number = request.form.get('insurance_number')
        patient.emergency_contact = request.form.get('emergency_contact')
        db.session.commit()
        flash('Patient mis à jour !')
        return redirect(url_for('patients.view_patient', patient_id=patient.id))

    return render_template('patients/edit.html', patient=patient)

@patients_bp.route('/<int:patient_id>/delete', methods=['POST'])
@login_required
def delete_patient(patient_id):
    if current_user.role != 'admin':
        flash('Accès interdit !')
        return redirect(url_for('users.dashboard'))

    patient = Patient.query.get_or_404(patient_id)
    db.session.delete(patient)
    db.session.commit()
    flash('Patient supprimé !')
    return redirect(url_for('patients.list_patients'))
