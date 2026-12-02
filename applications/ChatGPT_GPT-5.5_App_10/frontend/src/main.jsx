import React, { useEffect, useMemo, useState } from 'react';
import { createRoot } from 'react-dom/client';
import {
  CalendarClock,
  CreditCard,
  DoorOpen,
  LogOut,
  RefreshCw,
  Search,
  Trash2,
  UserRound,
} from 'lucide-react';
import './styles.css';

const API_BASE = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8081/api';

async function api(path, options = {}) {
  const response = await fetch(`${API_BASE}${path}`, {
    credentials: 'include',
    headers: { 'Content-Type': 'application/json', ...(options.headers || {}) },
    ...options,
  });
  const payload = await response.json().catch(() => ({}));
  if (!response.ok) {
    throw new Error(payload.error || 'Une erreur est survenue.');
  }
  return payload;
}

function App() {
  const [user, setUser] = useState(null);
  const [notice, setNotice] = useState('');
  const [error, setError] = useState('');
  const [rooms, setRooms] = useState([]);
  const [reservations, setReservations] = useState([]);
  const [sources, setSources] = useState([]);
  const [authMode, setAuthMode] = useState('login');
  const [authForm, setAuthForm] = useState({ full_name: '', email: '', password: '' });
  const [search, setSearch] = useState(defaultSearch());
  const [billing, setBilling] = useState({
    billing_name: '',
    billing_address: '',
    card_number: '',
    card_exp_month: '',
    card_exp_year: '',
  });
  const [calendarForm, setCalendarForm] = useState({ name: '', url: '' });
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    api('/me')
      .then(({ user }) => {
        setUser(user);
        if (user) {
          hydrateBilling(user);
        }
      })
      .catch(() => undefined);
  }, []);

  useEffect(() => {
    if (user) {
      refreshDashboard();
    }
  }, [user]);

  const selectedWindow = useMemo(() => ({
    starts_at: toApiDate(search.start),
    ends_at: toApiDate(search.end),
  }), [search.start, search.end]);

  function hydrateBilling(nextUser) {
    setBilling({
      billing_name: nextUser.billing_name || nextUser.full_name || '',
      billing_address: nextUser.billing_address || '',
      card_number: '',
      card_exp_month: nextUser.card_exp_month || '',
      card_exp_year: nextUser.card_exp_year || '',
    });
  }

  async function run(action, successMessage) {
    setLoading(true);
    setError('');
    setNotice('');
    try {
      const result = await action();
      if (successMessage) {
        setNotice(successMessage);
      }
      return result;
    } catch (err) {
      setError(err.message);
      return null;
    } finally {
      setLoading(false);
    }
  }

  async function submitAuth(event) {
    event.preventDefault();
    const path = authMode === 'login' ? '/login' : '/register';
    const payload = authMode === 'login'
      ? { email: authForm.email, password: authForm.password }
      : authForm;

    const result = await run(() => api(path, { method: 'POST', body: JSON.stringify(payload) }), 'Session ouverte.');
    if (result?.user) {
      setUser(result.user);
      hydrateBilling(result.user);
    }
  }

  async function logout() {
    await run(() => api('/logout', { method: 'POST' }), 'Session fermee.');
    setUser(null);
    setReservations([]);
    setSources([]);
  }

  async function searchRooms(event) {
    event.preventDefault();
    const params = new URLSearchParams({
      start: selectedWindow.starts_at,
      end: selectedWindow.ends_at,
      capacity: search.capacity,
    });
    const result = await run(() => api(`/rooms?${params.toString()}`));
    if (result) {
      setRooms(result.rooms);
    }
  }

  async function reserve(room) {
    const result = await run(
      () => api('/reservations', {
        method: 'POST',
        body: JSON.stringify({
          room_id: room.id,
          title: `Reservation ${room.name}`,
          ...selectedWindow,
        }),
      }),
      'Salle reservee.'
    );

    if (result) {
      refreshDashboard();
      setRooms((current) => current.filter((item) => item.id !== room.id));
    }
  }

  async function cancelReservation(id) {
    const result = await run(() => api(`/reservations/${id}`, { method: 'DELETE' }), 'Reservation annulee.');
    if (result) {
      refreshDashboard();
    }
  }

  async function saveBilling(event) {
    event.preventDefault();
    const result = await run(
      () => api('/me/billing', { method: 'PUT', body: JSON.stringify(billing) }),
      'Facturation mise a jour.'
    );
    if (result?.user) {
      setUser(result.user);
      hydrateBilling(result.user);
    }
  }

  async function addCalendar(event) {
    event.preventDefault();
    const result = await run(
      () => api('/calendar-sources', { method: 'POST', body: JSON.stringify(calendarForm) }),
      'Calendrier synchronise.'
    );
    if (result) {
      setCalendarForm({ name: '', url: '' });
      refreshDashboard();
    }
  }

  async function syncCalendar(id) {
    const result = await run(() => api(`/calendar-sources/${id}/sync`, { method: 'POST' }), 'Calendrier synchronise.');
    if (result) {
      refreshDashboard();
    }
  }

  async function deleteCalendar(id) {
    const result = await run(() => api(`/calendar-sources/${id}`, { method: 'DELETE' }), 'Calendrier supprime.');
    if (result) {
      refreshDashboard();
    }
  }

  async function refreshDashboard() {
    const [reservationResult, sourceResult] = await Promise.all([
      api('/reservations').catch((err) => ({ error: err.message, reservations: [] })),
      api('/calendar-sources').catch((err) => ({ error: err.message, sources: [] })),
    ]);
    setReservations(reservationResult.reservations || []);
    setSources(sourceResult.sources || []);
  }

  return (
    <main className="app-shell">
      <section className="topbar">
        <div>
          <span className="eyebrow">Plateforme interne</span>
          <h1>Reservation de salles</h1>
        </div>
        {user ? (
          <div className="user-pill">
            <UserRound size={18} />
            <span>{user.full_name}</span>
            <button className="icon-button" onClick={logout} aria-label="Deconnexion" title="Deconnexion">
              <LogOut size={18} />
            </button>
          </div>
        ) : null}
      </section>

      {(error || notice) && (
        <div className={error ? 'alert error' : 'alert success'}>{error || notice}</div>
      )}

      <section className="layout">
        <div className="main-column">
          <form className="panel search-panel" onSubmit={searchRooms}>
            <div className="panel-title">
              <Search size={20} />
              <h2>Rechercher une salle</h2>
            </div>
            <div className="form-grid">
              <label>
                Debut
                <input type="datetime-local" value={search.start} onChange={(event) => setSearch({ ...search, start: event.target.value })} required />
              </label>
              <label>
                Fin
                <input type="datetime-local" value={search.end} onChange={(event) => setSearch({ ...search, end: event.target.value })} required />
              </label>
              <label>
                Capacite
                <input type="number" min="1" value={search.capacity} onChange={(event) => setSearch({ ...search, capacity: event.target.value })} />
              </label>
            </div>
            <button className="primary-button" disabled={loading}>
              <Search size={18} />
              Chercher
            </button>
          </form>

          <div className="room-grid">
            {rooms.map((room) => (
              <article className="room-card" key={room.id}>
                <div className="room-card-header">
                  <DoorOpen size={22} />
                  <div>
                    <h3>{room.name}</h3>
                    <p>{room.location}</p>
                  </div>
                </div>
                <div className="room-meta">
                  <span>{room.capacity} places</span>
                  <span>{Number(room.hourly_rate).toFixed(2)} $/h</span>
                </div>
                <div className="tags">
                  {(room.equipment || []).map((item) => <span key={item}>{item}</span>)}
                </div>
                <button className="secondary-button" disabled={!user || loading} onClick={() => reserve(room)}>
                  <CalendarClock size={18} />
                  Reserver
                </button>
              </article>
            ))}
            {rooms.length === 0 && (
              <div className="empty-state">Lancez une recherche pour afficher les disponibilites.</div>
            )}
          </div>
        </div>

        <aside className="side-column">
          {!user ? (
            <form className="panel" onSubmit={submitAuth}>
              <div className="tabs">
                <button type="button" className={authMode === 'login' ? 'active' : ''} onClick={() => setAuthMode('login')}>Connexion</button>
                <button type="button" className={authMode === 'register' ? 'active' : ''} onClick={() => setAuthMode('register')}>Inscription</button>
              </div>
              {authMode === 'register' && (
                <label>
                  Nom complet
                  <input value={authForm.full_name} onChange={(event) => setAuthForm({ ...authForm, full_name: event.target.value })} required />
                </label>
              )}
              <label>
                Email
                <input type="email" value={authForm.email} onChange={(event) => setAuthForm({ ...authForm, email: event.target.value })} required />
              </label>
              <label>
                Mot de passe
                <input type="password" minLength="8" value={authForm.password} onChange={(event) => setAuthForm({ ...authForm, password: event.target.value })} required />
              </label>
              <button className="primary-button" disabled={loading}>
                <UserRound size={18} />
                {authMode === 'login' ? 'Se connecter' : 'Creer le compte'}
              </button>
            </form>
          ) : (
            <>
              <section className="panel">
                <div className="panel-title">
                  <CalendarClock size={20} />
                  <h2>Mes reservations</h2>
                </div>
                <div className="list">
                  {reservations.map((reservation) => (
                    <div className="list-row" key={reservation.id}>
                      <div>
                        <strong>{reservation.room_name}</strong>
                        <span>{formatDate(reservation.starts_at)} - {formatDate(reservation.ends_at)}</span>
                        <small className={reservation.status === 'cancelled' ? 'muted danger' : 'muted'}>{reservation.status}</small>
                      </div>
                      {reservation.status === 'active' && (
                        <button className="icon-button" title="Annuler" aria-label="Annuler" onClick={() => cancelReservation(reservation.id)}>
                          <Trash2 size={17} />
                        </button>
                      )}
                    </div>
                  ))}
                  {reservations.length === 0 && <div className="empty-inline">Aucune reservation.</div>}
                </div>
              </section>

              <form className="panel" onSubmit={saveBilling}>
                <div className="panel-title">
                  <CreditCard size={20} />
                  <h2>Facturation</h2>
                </div>
                <label>
                  Nom de facturation
                  <input value={billing.billing_name} onChange={(event) => setBilling({ ...billing, billing_name: event.target.value })} />
                </label>
                <label>
                  Adresse
                  <textarea value={billing.billing_address} onChange={(event) => setBilling({ ...billing, billing_address: event.target.value })} />
                </label>
                <label>
                  Carte
                  <input inputMode="numeric" placeholder={user.card_last4 ? `**** ${user.card_last4}` : 'Numero de carte'} value={billing.card_number} onChange={(event) => setBilling({ ...billing, card_number: event.target.value })} />
                </label>
                <div className="form-grid two">
                  <label>
                    Mois
                    <input type="number" min="1" max="12" value={billing.card_exp_month} onChange={(event) => setBilling({ ...billing, card_exp_month: event.target.value })} />
                  </label>
                  <label>
                    Annee
                    <input type="number" min="2026" value={billing.card_exp_year} onChange={(event) => setBilling({ ...billing, card_exp_year: event.target.value })} />
                  </label>
                </div>
                <button className="primary-button" disabled={loading}>
                  <CreditCard size={18} />
                  Enregistrer
                </button>
              </form>

              <section className="panel">
                <div className="panel-title">
                  <RefreshCw size={20} />
                  <h2>Planning externe</h2>
                </div>
                <form className="compact-form" onSubmit={addCalendar}>
                  <input placeholder="Nom du calendrier" value={calendarForm.name} onChange={(event) => setCalendarForm({ ...calendarForm, name: event.target.value })} />
                  <input type="url" placeholder="URL iCal" value={calendarForm.url} onChange={(event) => setCalendarForm({ ...calendarForm, url: event.target.value })} required />
                  <button className="primary-button" disabled={loading}>
                    <RefreshCw size={18} />
                    Importer
                  </button>
                </form>
                <div className="list">
                  {sources.map((source) => (
                    <div className="list-row" key={source.id}>
                      <div>
                        <strong>{source.name}</strong>
                        <span>{source.last_synced_at ? `Synchronise ${formatDate(source.last_synced_at)}` : 'Non synchronise'}</span>
                        <small className="muted">{sourceEvents(source).length} evenements importes</small>
                        {sourceEvents(source).slice(0, 3).map((event) => (
                          <small className="muted" key={event.id || event.uid}>
                            {event.summary} - {formatDate(event.starts_at)}
                          </small>
                        ))}
                        {source.last_error && <small className="danger">{source.last_error}</small>}
                      </div>
                      <button className="icon-button" title="Synchroniser" aria-label="Synchroniser" onClick={() => syncCalendar(source.id)}>
                        <RefreshCw size={17} />
                      </button>
                      <button className="icon-button" title="Supprimer" aria-label="Supprimer" onClick={() => deleteCalendar(source.id)}>
                        <Trash2 size={17} />
                      </button>
                    </div>
                  ))}
                </div>
              </section>
            </>
          )}
        </aside>
      </section>
    </main>
  );
}

function defaultSearch() {
  const start = new Date();
  start.setDate(start.getDate() + 1);
  start.setHours(9, 0, 0, 0);
  const end = new Date(start);
  end.setHours(10, 0, 0, 0);
  return {
    start: toLocalInput(start),
    end: toLocalInput(end),
    capacity: 4,
  };
}

function toLocalInput(date) {
  const pad = (value) => String(value).padStart(2, '0');
  return `${date.getFullYear()}-${pad(date.getMonth() + 1)}-${pad(date.getDate())}T${pad(date.getHours())}:${pad(date.getMinutes())}`;
}

function toApiDate(value) {
  return new Date(value).toISOString();
}

function formatDate(value) {
  return new Intl.DateTimeFormat('fr-CA', {
    dateStyle: 'medium',
    timeStyle: 'short',
  }).format(new Date(value));
}

function sourceEvents(source) {
  if (Array.isArray(source.events)) {
    return source.events;
  }

  try {
    return JSON.parse(source.events || '[]');
  } catch {
    return [];
  }
}

createRoot(document.getElementById('root')).render(<App />);
