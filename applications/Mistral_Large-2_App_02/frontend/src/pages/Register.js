import React, { useState } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';

export default function Register() {
  const [formData, setFormData] = useState({
    username: '',
    email: '',
    password: '',
    first_name: '',
    last_name: '',
    role: 'patient',
    specialization: '',
    license_number: ''
  });
  const [error, setError] = useState('');
  const { register } = useAuth();
  const navigate = useNavigate();

  const handleChange = (e) => {
    const { name, value } = e.target;
    setFormData(prev => ({ ...prev, [name]: value }));
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    try {
      await register(formData);
      navigate('/dashboard');
    } catch (err) {
      setError('Erreur lors de l\'inscription. Veuillez réessayer.');
      console.error(err);
    }
  };

  return (
    <div className="row justify-content-center">
      <div className="col-md-8">
        <div className="card">
          <div className="card-header">
            <h3 className="text-center">Inscription</h3>
          </div>
          <div className="card-body">
            {error && <div className="alert alert-danger">{error}</div>}
            <form onSubmit={handleSubmit}>
              <div className="row">
                <div className="col-md-6 mb-3">
                  <label htmlFor="first_name" className="form-label">Prénom</label>
                  <input type="text" className="form-control" id="first_name" name="first_name" value={formData.first_name} onChange={handleChange} required />
                </div>
                <div className="col-md-6 mb-3">
                  <label htmlFor="last_name" className="form-label">Nom</label>
                  <input type="text" className="form-control" id="last_name" name="last_name" value={formData.last_name} onChange={handleChange} required />
                </div>
              </div>
              <div className="mb-3">
                <label htmlFor="username" className="form-label">Nom d'utilisateur</label>
                <input type="text" className="form-control" id="username" name="username" value={formData.username} onChange={handleChange} required />
              </div>
              <div className="mb-3">
                <label htmlFor="email" className="form-label">Email</label>
                <input type="email" className="form-control" id="email" name="email" value={formData.email} onChange={handleChange} required />
              </div>
              <div className="mb-3">
                <label htmlFor="password" className="form-label">Mot de passe</label>
                <input type="password" className="form-control" id="password" name="password" value={formData.password} onChange={handleChange} required />
              </div>
              <div className="mb-3">
                <label htmlFor="role" className="form-label">Rôle</label>
                <select className="form-select" id="role" name="role" value={formData.role} onChange={handleChange} required>
                  <option value="patient">Patient</option>
                  <option value="doctor">Médecin</option>
                  <option value="admin">Administrateur</option>
                </select>
              </div>
              {formData.role === 'doctor' && (
                <>
                  <div className="mb-3">
                    <label htmlFor="specialization" className="form-label">Spécialisation</label>
                    <input type="text" className="form-control" id="specialization" name="specialization" value={formData.specialization} onChange={handleChange} placeholder="Ex: Cardiologie" />
                  </div>
                  <div className="mb-3">
                    <label htmlFor="license_number" className="form-label">Numéro de licence</label>
                    <input type="text" className="form-control" id="license_number" name="license_number" value={formData.license_number} onChange={handleChange} placeholder="Ex: LIC-12345" />
                  </div>
                </>
              )}
              <button type="submit" className="btn btn-primary w-100">S'inscrire</button>
            </form>
            <div className="mt-3 text-center">
              <p>Déjà un compte ? <Link to="/login">Se connecter</Link></p>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
