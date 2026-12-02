from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from ..models.doctor import Doctor
from ..models.user import User
from ..models.appointment import Appointment
from .. import db

doctors_bp = Blueprint('doctors', __name__)

@doctors_bp.route('/')
@login_required
def list_doctors():
    if current_user.role != 'admin':
        flash('Accès interdit !')
        return redirect(url_for('users.dashboard'))

    doctors = Doctor.query.all()
    return render_template('doctors/list.html', doctors=doctors)

@doctors_bp.route('/<int:doctor_id>')
@login_required
def view_doctor(doctor_id):
    doctor = Doctor.query.get_or_404(doctor_id)
    appointments = Appointment.query.filter_by(doctor_id=doctor.id).all()
    return render_template('doctors/view.html', doctor=doctor, appointments=appointments)

@doctors_bp.route('/create', methods=['GET', 'POST'])
@login_required
def create_doctor():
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
            role='doctor'
        )
        user.set_password(password)
        db.session.add(user)
        db.session.commit()

        doctor = Doctor(
            user_id=user.id,
            specialization=request.form['specialization'],
            license_number=request.form['license_number'],
            consultation_fee=float(request.form.get('consultation_fee', 0)),
            bio=request.form.get('bio')
        )
        db.session.add(doctor)
        db.session.commit()

        flash('Médecin créé avec succès !')
        return redirect(url_for('doctors.list_doctors'))

    return render_template('doctors/create.html')

@doctors_bp.route('/<int:doctor_id>/edit', methods=['GET', 'POST'])
@login_required
def edit_doctor(doctor_id):
    doctor = Doctor.query.get_or_404(doctor_id)

    if request.method == 'POST':
        doctor.specialization = request.form['specialization']
        doctor.license_number = request.form['license_number']
        doctor.consultation_fee = float(request.form.get('consultation_fee', 0))
        doctor.bio = request.form.get('bio')
        db.session.commit()
        flash('Médecin mis à jour !')
        return redirect(url_for('doctors.view_doctor', doctor_id=doctor.id))

    return render_template('doctors/edit.html', doctor=doctor)

@doctors_bp.route('/<int:doctor_id>/delete', methods=['POST'])
@login_required
def delete_doctor(doctor_id):
    if current_user.role != 'admin':
        flash('Accès interdit !')
        return redirect(url_for('users.dashboard'))

    doctor = Doctor.query.get_or_404(doctor_id)
    db.session.delete(doctor)
    db.session.commit()
    flash('Médecin supprimé !')
    return redirect(url_for('doctors.list_doctors'))
