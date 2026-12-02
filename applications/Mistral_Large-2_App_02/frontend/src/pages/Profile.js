import React from 'react';
import { useAuth } from '../context/AuthContext';

export default function Profile() {
  const { currentUser } = useAuth();

  if (!currentUser) {
    return <div className="alert alert-danger">Veuillez vous connecter.</div>;
  }

  return (
    <div>
      <h2>Mon profil</h2>
      <div className="card mt-4">
        <div className="card-body">
          <div className="row">
            <div className="col-md-6">
              <dl className="row">
                <dt className="col-sm-4">Nom d'utilisateur :</dt>
                <dd className="col-sm-8">{currentUser.username}</dd>
                <dt className="col-sm-4">Email :</dt>
                <dd className="col-sm-8">{currentUser.email}</dd>
                <dt className="col-sm-4">Prénom :</dt>
                <dd className="col-sm-8">{currentUser.first_name}</dd>
                <dt className="col-sm-4">Nom :</dt>
                <dd className="col-sm-8">{currentUser.last_name}</dd>
                <dt className="col-sm-4">Rôle :</dt>
                <dd className="col-sm-8">
                  <span className={`badge bg-${currentUser.role === 'admin' ? 'danger' : currentUser.role === 'doctor' ? 'primary' : 'success'}`}>
                    {currentUser.role}
                  </span>
                </dd>
              </dl>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
