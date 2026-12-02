import React, { useState } from 'react';
import { Login } from './components/Login';
import { Register } from './components/Register';
import { Catalog } from './components/Catalog';
import { Cart } from './components/Cart';
import { Orders } from './components/Orders';
import { Profile } from './components/Profile';
import { AdminPanel } from './components/AdminPanel';
import { Navbar } from './components/Navbar';

export const App: React.FC = () => {
  const [token, setToken] = useState<string | null>(localStorage.getItem('token'));
  const [role, setRole] = useState<string | null>(localStorage.getItem('role'));
  const [view, setView] = useState<string>('catalog');
  const [isRegistering, setIsRegistering] = useState<boolean>(false);

  const handleLoginSuccess = (newToken: string, newRole: string) => {
    localStorage.setItem('token', newToken);
    localStorage.setItem('role', newRole);
    setToken(newToken);
    setRole(newRole);
    setView('catalog');
  };

  const handleLogout = () => {
    localStorage.removeItem('token');
    localStorage.removeItem('role');
    setToken(null);
    setRole(null);
    setView('catalog');
  };

  if (!token) {
    return (
      <div className="min-h-screen bg-gray-100 py-12 px-4 sm:px-6 lg:px-8">
        {isRegistering ? (
          <div>
            <Register onRegisterSuccess={() => setIsRegistering(false)} />
            <p className="text-center mt-4 text-sm text-gray-600">
              Déjà un compte ?{' '}
              <button onClick={() => setIsRegistering(false)} className="text-blue-600 hover:underline font-medium">
                Se connecter
              </button>
            </p>
          </div>
        ) : (
          <div>
            <Login onLoginSuccess={handleLoginSuccess} />
            <p className="text-center mt-4 text-sm text-gray-600">
              Pas encore de compte ?{' '}
              <button onClick={() => setIsRegistering(true)} className="text-green-600 hover:underline font-medium">
                Créer un compte
              </button>
            </p>
          </div>
        )}
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gray-50">
      <Navbar currentView={view} setView={setView} role={role} onLogout={handleLogout} />
      <main className="max-w-7xl mx-auto py-6 sm:px-6 lg:px-8">
        {view === 'catalog' && <Catalog />}
        {view === 'cart' && <Cart />}
        {view === 'orders' && <Orders />}
        {view === 'profile' && <Profile />}
        {view === 'admin' && role === 'admin' && <AdminPanel />}
      </main>
    </div>
  );
};

export default App;
