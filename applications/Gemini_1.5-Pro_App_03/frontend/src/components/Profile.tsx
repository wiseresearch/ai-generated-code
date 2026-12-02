import React, { useState, useEffect } from 'react';

interface UserProfile {
  name: string;
  email: string;
  role: string;
}

export const Profile: React.FC = () => {
  const [profile, setProfile] = useState<UserProfile | null>(null);
  const token = localStorage.getItem('token');

  useEffect(() => {
    const fetchProfile = async () => {
      try {
        const response = await fetch('http://localhost:5002/api/auth/me', {
          headers: { 'Authorization': `Bearer ${token}` }
        });
        if (response.ok) {
          const data = await response.json();
          setProfile(data);
        }
      } catch (err) {
        console.error('Erreur profil', err);
      }
    };
    if (token) fetchProfile();
  }, [token]);

  if (!profile) {
    return <div className="p-4 text-gray-600">Chargement du profil...</div>;
  }

  return (
    <div className="max-w-md mx-auto bg-white rounded-lg shadow-md overflow-hidden mt-10">
      <div className="bg-blue-600 p-4">
        <h2 className="text-xl font-bold text-white text-center">Mon Profil</h2>
      </div>
      <div className="p-6 space-y-4">
        <div>
          <span className="block text-xs font-bold text-gray-400 uppercase">Nom complet</span>
          <span className="text-lg font-medium text-gray-800">{profile.name}</span>
        </div>
        <div>
          <span className="block text-xs font-bold text-gray-400 uppercase">Adresse Email</span>
          <span className="text-lg font-medium text-gray-800">{profile.email}</span>
        </div>
        <div>
          <span className="block text-xs font-bold text-gray-400 uppercase">Type de compte</span>
          <span className="inline-block mt-1 px-3 py-1 rounded-full text-xs font-semibold bg-gray-100 text-gray-800 uppercase">
            {profile.role}
          </span>
        </div>
      </div>
    </div>
  );
};
