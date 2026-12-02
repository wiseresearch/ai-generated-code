import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import axios from 'axios';
import { useAuth } from '../context/AuthContext';

export default function AppointmentsList() {
  const [appointments, setAppointments] = useState([]);
  const [loading, setLoading] = useState(true);
  const { currentUser } = useAuth();

  useEffect(() => {
    const fetchAppointments = async () => {
      try {
        const response = await axios.get('http://localhost:5000/api/appointments');
        setAppointments(response.data);
      } catch (error) {
        console.error('Error fetching appointments:', error);
      } finally {
        setLoading(false);
      }
    };

    if (currentUser) {
      fetchAppointments();
    }
  }, [currentUser]);

  if (loading) {
    return <div className="text-center">Chargement...</div>;
  }

  return (
    <div>
      <div className="d-flex justify-content-between align-items-center mb-4">
        <h2>
          {currentUser?.role === 'admin' && 'Tous les rendez-vous'}
          {currentUser?.role === 'doctor' && 'Mes rendez-vous'}
          {currentUser?.role === 'patient' && 'Mes rendez-vous'}
        </h2>
        {(currentUser?.role === 'admin' || currentUser?.role === 'doctor') && (
          <Link to="/appointments/create" className="btn btn-primary">Nouveau rendez-vous</Link>
        )}
      </div>
      <div className="table-responsive">
        <table className="table table-hover">
          <thead>
            <tr>
              <th>ID</th>
              <th>Patient</th>
              <th>Médecin</th>
              <th>Date</th>
              <th>Statut</th>
              <th>Actions</th>
            </tr>
          </thead>
          <tbody>
            {appointments.map(appointment => (
              <tr key={appointment.id}>
                <td>{appointment.id}</td>
                <td>{appointment.patient_name}</td>
                <td>{appointment.doctor_name}</td>
                <td>{new Date(appointment.appointment_date).toLocaleString('fr-FR')}</td>
                <td>
                  <span className={`badge bg-${appointment.status === 'scheduled' ? 'primary' : appointment.status === 'completed' ? 'success' : 'danger'}`}>
                    {appointment.status}
                  </span>
                </td>
                <td>
                  <Link to={`/appointments/${appointment.id}`} className="btn btn-sm btn-info">Voir</Link>
                  {appointment.status === 'scheduled' && currentUser?.role === 'doctor' && (
                    <Link to={`/consultations/appointment/${appointment.id}/create`} className="btn btn-sm btn-success">Consulter</Link>
                  )}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
