import React, { useState, useContext } from 'react';
import { AuthProvider, AuthContext } from './context/AuthContext';
import { Navbar } from './components/Navbar';
import { Sidebar } from './components/Sidebar';
import { Login } from './pages/Login';
import { Register } from './pages/Register';
import { Dashboard } from './pages/Dashboard';
import { UserManagement } from './pages/UserManagement';
import { DataManagement } from './pages/DataManagement';

const DashboardContainer: React.FC = () => {
  const { token } = useContext(AuthContext);
  const [view, setView] = useState('dashboard');
  const [authView, setAuthView] = useState<'login' | 'register'>('login');

  // Si l'utilisateur n'est pas connecté, on affiche l'écran de Login ou Register
  if (!token) {
    return (
      <div style={{ display: 'flex', justifyContent: 'center', alignItems: 'center', minHeight: '100vh', backgroundColor: '#f3f4f6' }}>
        {authView === 'login' ? (
          <Login onToggleRegister={() => setAuthView('register')} />
        ) : (
          <Register onToggleLogin={() => setAuthView('login')} />
        )}
      </div>
    );
  }

  // Si l'utilisateur est connecté, on affiche l'interface d'administration unifiée
  return (
    <div style={{ display: 'flex', flexDirection: 'column', minHeight: '100vh', backgroundColor: '#f9fafb' }}>
      <Navbar />
      <div style={{ display: 'flex', flex: 1 }}>
        <Sidebar currentView={view} setView={setView} />
        <main style={{ flex: 1, padding: '2rem' }}>
          {view === 'dashboard' && <Dashboard />}
          {view === 'data' && <DataManagement />}
          {view === 'users' && <UserManagement />}
        </main>
      </div>
    </div>
  );
};

export default function App() {
  return (
    <AuthProvider>
      <DashboardContainer />
    </AuthProvider>
  );
}
