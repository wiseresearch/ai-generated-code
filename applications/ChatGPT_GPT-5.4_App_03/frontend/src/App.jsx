import { useEffect, useState } from 'react';
import AuthPanel from './components/AuthPanel';
import BillingForm from './components/BillingForm';
import Dashboard from './components/Dashboard';
import RoomSearch from './components/RoomSearch';
import { api } from './lib/api';

export default function App() {
  const [user, setUser] = useState(null);
  const [rooms, setRooms] = useState([]);
  const [reservations, setReservations] = useState([]);
  const [billing, setBilling] = useState(null);
  const [externalCalendar, setExternalCalendar] = useState(null);
  const [externalEvents, setExternalEvents] = useState([]);
  const [message, setMessage] = useState('');
  const [loading, setLoading] = useState(false);
  const [searchLoading, setSearchLoading] = useState(false);
  const [billingLoading, setBillingLoading] = useState(false);
  const [syncLoading, setSyncLoading] = useState(false);

  const loadSession = async () => {
    try {
      const me = await api.me();
      setUser(me.user);
      await loadDashboard();
    } catch {
      setUser(null);
    }
  };

  const loadDashboard = async () => {
    const data = await api.dashboard();
    setReservations(data.reservations);
    setBilling(data.billing);
    setExternalCalendar(data.externalCalendar);
    setExternalEvents(data.externalEvents);
  };

  useEffect(() => {
    loadSession();
  }, []);

  const handleError = (error) => {
    setMessage(error.message || 'Une erreur est survenue.');
  };

  const handleRegister = async (payload) => {
    setLoading(true);
    setMessage('');
    try {
      const data = await api.register(payload);
      setUser(data.user);
      await loadDashboard();
      setMessage('Compte cree et session ouverte.');
    } catch (error) {
      handleError(error);
    } finally {
      setLoading(false);
    }
  };

  const handleLogin = async (payload) => {
    setLoading(true);
    setMessage('');
    try {
      const data = await api.login(payload);
      setUser(data.user);
      await loadDashboard();
      setMessage('Connexion reussie.');
    } catch (error) {
      handleError(error);
    } finally {
      setLoading(false);
    }
  };

  const handleLogout = async () => {
    await api.logout();
    setUser(null);
    setReservations([]);
    setBilling(null);
    setExternalCalendar(null);
    setExternalEvents([]);
    setMessage('Session fermee.');
  };

  const handleSearch = async (start, end) => {
    setSearchLoading(true);
    setMessage('');
    try {
      const data = await api.searchRooms(new Date(start).toISOString(), new Date(end).toISOString());
      setRooms(data.rooms);
      setMessage(`${data.rooms.length} salle(s) disponible(s).`);
    } catch (error) {
      handleError(error);
    } finally {
      setSearchLoading(false);
    }
  };

  const handleReserve = async (payload) => {
    setMessage('');
    try {
      await api.createReservation(payload);
      await loadDashboard();
      setMessage('Reservation enregistree.');
    } catch (error) {
      handleError(error);
    }
  };

  const handleCancel = async (id) => {
    setMessage('');
    try {
      await api.deleteReservation(id);
      await loadDashboard();
      setMessage('Reservation annulee.');
    } catch (error) {
      handleError(error);
    }
  };

  const handleBillingSave = async (payload) => {
    setBillingLoading(true);
    setMessage('');
    try {
      const data = await api.updateBilling(payload);
      setBilling(data.billing);
      setMessage('Informations de facturation mises a jour.');
    } catch (error) {
      handleError(error);
    } finally {
      setBillingLoading(false);
    }
  };

  const handleSyncCalendar = async (url) => {
    setSyncLoading(true);
    setMessage('');
    try {
      const data = await api.syncCalendar({ url });
      setExternalCalendar(data.calendar);
      setExternalEvents(data.events);
      setMessage('Calendrier synchronise.');
    } catch (error) {
      handleError(error);
    } finally {
      setSyncLoading(false);
    }
  };

  return (
    <div className="app-shell">
      <header className="hero">
        <div className="hero-copy">
          <p className="eyebrow">MeetingHub</p>
          <h1>Reservez vos salles de reunion sans friction.</h1>
          <p>
            Recherchez les disponibilites, gerez vos reservations et centralisez votre planning interne avec votre calendrier externe.
          </p>
        </div>

        <div className="hero-side">
          {user ? (
            <div className="welcome-card">
              <p className="muted">Connecte en tant que</p>
              <h2>{user.full_name}</h2>
              <p>{user.email}</p>
              <button className="secondary" onClick={handleLogout} type="button">
                Se deconnecter
              </button>
            </div>
          ) : (
            <AuthPanel onLogin={handleLogin} onRegister={handleRegister} loading={loading} />
          )}
        </div>
      </header>

      {message ? <div className="flash">{message}</div> : null}

      <main className="content-stack">
        <RoomSearch rooms={rooms} onSearch={handleSearch} onReserve={handleReserve} loading={searchLoading} canReserve={Boolean(user)} />

        {user ? (
          <>
            <Dashboard
              reservations={reservations}
              externalCalendar={externalCalendar}
              externalEvents={externalEvents}
              onCancel={handleCancel}
              onSyncCalendar={handleSyncCalendar}
              syncLoading={syncLoading}
            />
            <BillingForm billing={billing} onSave={handleBillingSave} loading={billingLoading} />
          </>
        ) : null}
      </main>
    </div>
  );
}

