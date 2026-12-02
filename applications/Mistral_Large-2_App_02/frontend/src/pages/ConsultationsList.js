import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import axios from 'axios';
import { useAuth } from '../context/AuthContext';

export default function ConsultationsList() {
  const [consultations, setConsultations] = useState([]);
  const [loading, setLoading] = useState(true);
  const { currentUser } = useAuth();

  useEffect(() => {
    const fetchConsultations = async () => {
      try {
        const response = await axios.get('http://localhost:5000/api/consultations');
        setConsultations(response.data);
      } catch (error) {
        console.error('Error fetching consultations:', error);
      } finally {
        setLoading(false);
      }
    };

    if (currentUser) {
      fetchConsultations();
    }
  }, [currentUser]);

  if (loading) {
    return <div className="text-center">Chargement...</div>;
  }

  return (
    <div>
      <h2>
        {currentUser?.role === 'admin' && 'Toutes les consultations'}
        {currentUser?.role === 'doctor' && 'Mes consultations'}
        {currentUser?.role === 'patient' && 'Mes consultations'}
      </h2>
      <div className="table-responsive mt-4">
        <table className="table table-hover">
          <thead>
            <tr>
              <th>ID</th>
              <th>Patient</th>
              <th>Médecin</th>
              <th>Date</th>
              <th>Diagnostic</th>
              <th>Statut</th>
              <th>Actions</th>
            </tr>
          </thead>
          <tbody>
            {consultations.map(consultation => (
              <tr key={consultation.id}>
                <td>{consultation.id}</td>
                <td>{consultation.patient_name}</td>
                <td>{consultation.doctor_name}</td>
                <td>{new Date(consultation.consultation_date).toLocaleString('fr-FR')}</td>
                <td>{consultation.diagnosis || 'Non spécifié'}</td>
                <td>
                  <span className={`badge bg-${consultation.status === 'completed' ? 'success' : consultation.status === 'follow_up' ? 'warning' : 'info'}`}>
                    {consultation.status}
                  </span>
                </td>
                <td>
                  <Link to={`/consultations/${consultation.id}`} className="btn btn-sm btn-info">Voir</Link>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
