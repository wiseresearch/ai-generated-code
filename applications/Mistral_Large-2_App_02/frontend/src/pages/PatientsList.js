import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import axios from 'axios';
import { useAuth } from '../context/AuthContext';

export default function PatientsList() {
  const [patients, setPatients] = useState([]);
  const [loading, setLoading] = useState(true);
  const { currentUser } = useAuth();

  useEffect(() => {
    const fetchPatients = async () => {
      try {
        const response = await axios.get('http://localhost:5000/api/patients');
        setPatients(response.data);
      } catch (error) {
        console.error('Error fetching patients:', error);
      } finally {
        setLoading(false);
      }
    };

    if (currentUser?.role === 'admin') {
      fetchPatients();
    }
  }, [currentUser]);

  if (loading) {
    return <div className="text-center">Chargement...</div>;
  }

  if (currentUser?.role !== 'admin') {
    return <div className="alert alert-danger">Accès interdit !</div>;
  }

  return (
    <div>
      <div className="d-flex justify-content-between align-items-center mb-4">
        <h2>Liste des patients</h2>
        <Link to="/patients/create" className="btn btn-primary">Ajouter un patient</Link>
      </div>
      <div className="table-responsive">
        <table className="table table-hover">
          <thead>
            <tr>
              <th>ID</th>
              <th>Nom</th>
              <th>Email</th>
              <th>Groupe sanguin</th>
              <th>Actions</th>
            </tr>
          </thead>
          <tbody>
            {patients.map(patient => (
              <tr key={patient.id}>
                <td>{patient.id}</td>
                <td>{patient.first_name} {patient.last_name}</td>
                <td>{patient.email}</td>
                <td>{patient.blood_type || 'Non spécifié'}</td>
                <td>
                  <Link to={`/patients/${patient.id}`} className="btn btn-sm btn-info">Voir</Link>
                  <Link to={`/patients/${patient.id}/edit`} className="btn btn-sm btn-warning">Modifier</Link>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
