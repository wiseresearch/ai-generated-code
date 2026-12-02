import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import axios from 'axios';

export default function Dashboard() {
  const { currentUser } = useAuth();
  const [stats, setStats] = useState({
    patients: 0,
    doctors: 0,
    appointments: 0,
    consultations: 0
  });
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchStats = async () => {
      try {
        if (currentUser?.role === 'admin') {
          const [patientsRes, doctorsRes, appointmentsRes, consultationsRes] = await Promise.all([
            axios.get('http://localhost:5000/api/patients'),
            axios.get('http://localhost:5000/api/doctors'),
            axios.get('http://localhost:5000/api/appointments'),
            axios.get('http://localhost:5000/api/consultations')
          ]);
          setStats({
            patients: patientsRes.data.length,
            doctors: doctorsRes.data.length,
            appointments: appointmentsRes.data.length,
            consultations: consultationsRes.data.length
          });
        } else if (currentUser?.role === 'doctor') {
          const [appointmentsRes, consultationsRes] = await Promise.all([
            axios.get('http://localhost:5000/api/appointments'),
            axios.get('http://localhost:5000/api/consultations')
          ]);
          setStats({
            appointments: appointmentsRes.data.length,
            consultations: consultationsRes.data.length
          });
        } else if (currentUser?.role === 'patient') {
          const [appointmentsRes, consultationsRes] = await Promise.all([
            axios.get('http://localhost:5000/api/appointments'),
            axios.get('http://localhost:5000/api/consultations')
          ]);
          setStats({
            appointments: appointmentsRes.data.length,
            consultations: consultationsRes.data.length
          });
        }
      } catch (error) {
        console.error('Error fetching stats:', error);
      } finally {
        setLoading(false);
      }
    };

    if (currentUser) {
      fetchStats();
    }
  }, [currentUser]);

  if (loading) {
    return <div className="text-center">Chargement...</div>;
  }

  return (
    <div>
      <h2>Tableau de bord</h2>
      {currentUser?.role === 'admin' && (
        <div className="row mt-4">
          <div className="col-md-3">
            <div className="card text-white bg-primary mb-3">
              <div className="card-body">
                <h5 className="card-title">Patients</h5>
                <p className="card-text h3">{stats.patients}</p>
              </div>
            </div>
          </div>
          <div className="col-md-3">
            <div className="card text-white bg-success mb-3">
              <div className="card-body">
                <h5 className="card-title">Médecins</h5>
                <p className="card-text h3">{stats.doctors}</p>
              </div>
            </div>
          </div>
          <div className="col-md-3">
            <div className="card text-white bg-info mb-3">
              <div className="card-body">
                <h5 className="card-title">Rendez-vous</h5>
                <p className="card-text h3">{stats.appointments}</p>
              </div>
            </div>
          </div>
          <div className="col-md-3">
            <div className="card text-white bg-warning mb-3">
              <div className="card-body">
                <h5 className="card-title">Consultations</h5>
                <p className="card-text h3">{stats.consultations}</p>
              </div>
            </div>
          </div>
        </div>
      )}
      <div className="row mt-4">
        <div className="col-md-12">
          <div className="card">
            <div className="card-header">
              <h5>
                {currentUser?.role === 'admin' && 'Tous les rendez-vous'}
                {currentUser?.role === 'doctor' && 'Mes rendez-vous'}
                {currentUser?.role === 'patient' && 'Mes rendez-vous'}
              </h5>
            </div>
            <div className="card-body">
              <Link to="/appointments" className="btn btn-primary">Voir les rendez-vous</Link>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
