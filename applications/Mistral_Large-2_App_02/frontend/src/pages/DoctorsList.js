import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import axios from 'axios';
import { useAuth } from '../context/AuthContext';

export default function DoctorsList() {
  const [doctors, setDoctors] = useState([]);
  const [loading, setLoading] = useState(true);
  const { currentUser } = useAuth();

  useEffect(() => {
    const fetchDoctors = async () => {
      try {
        const response = await axios.get('http://localhost:5000/api/doctors');
        setDoctors(response.data);
      } catch (error) {
        console.error('Error fetching doctors:', error);
      } finally {
        setLoading(false);
      }
    };

    if (currentUser?.role === 'admin') {
      fetchDoctors();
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
        <h2>Liste des médecins</h2>
        <Link to="/doctors/create" className="btn btn-primary">Ajouter un médecin</Link>
      </div>
      <div className="table-responsive">
        <table className="table table-hover">
          <thead>
            <tr>
              <th>ID</th>
              <th>Nom</th>
              <th>Spécialisation</th>
              <th>Numéro de licence</th>
              <th>Actions</th>
            </tr>
          </thead>
          <tbody>
            {doctors.map(doctor => (
              <tr key={doctor.id}>
                <td>{doctor.id}</td>
                <td>{doctor.first_name} {doctor.last_name}</td>
                <td>{doctor.specialization}</td>
                <td>{doctor.license_number}</td>
                <td>
                  <Link to={`/doctors/${doctor.id}`} className="btn btn-sm btn-info">Voir</Link>
                  <Link to={`/doctors/${doctor.id}/edit`} className="btn btn-sm btn-warning">Modifier</Link>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
