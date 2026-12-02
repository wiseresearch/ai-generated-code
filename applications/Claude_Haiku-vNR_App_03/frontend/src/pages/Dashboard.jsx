import React, { useEffect, useState, useContext } from 'react';
import { AuthContext } from '../context/AuthContext';
import api from '../utils/api';
import '../styles/Dashboard.css';

function Dashboard() {
    const { user } = useContext(AuthContext);
    const [reservations, setReservations] = useState([]);
    const [calendars, setCalendars] = useState([]);
    const [loading, setLoading] = useState(false);
    const [tab, setTab] = useState('reservations');
    const [calendarUrl, setCalendarUrl] = useState('');
    const [calendarName, setCalendarName] = useState('');
    const [error, setError] = useState('');

    useEffect(() => {
        loadData();
    }, []);

    const loadData = async () => {
        setLoading(true);
        try {
            const resRes = await api.get('/reservations/my-reservations');
            if (resRes.data.success) {
                setReservations(resRes.data.data);
            }

            const calRes = await api.get('/calendar/list');
            if (calRes.data.success) {
                setCalendars(calRes.data.data);
            }
        } catch (err) {
            setError('Erreur lors du chargement des données');
        } finally {
            setLoading(false);
        }
    };

    const handleAddCalendar = async (e) => {
        e.preventDefault();
        setError('');

        try {
            const response = await api.post('/calendar/add', {
                url: calendarUrl,
                name: calendarName
            });

            if (response.data.success) {
                setCalendars([...calendars, response.data.data]);
                setCalendarUrl('');
                setCalendarName('');
            }
        } catch (err) {
            setError(err.response?.data?.message || 'Erreur lors de l\'ajout du calendrier');
        }
    };

    const handleSyncCalendar = async (id) => {
        try {
            const response = await api.post(`/calendar/sync/${id}`);
            if (response.data.success) {
                alert(`Synchronisation réussie: ${response.data.data.synced} événements importés`);
                loadData();
            }
        } catch (err) {
            setError('Erreur lors de la synchronisation');
        }
    };

    const handleDeleteCalendar = async (id) => {
        if (window.confirm('Êtes-vous sûr?')) {
            try {
                await api.delete(`/calendar/delete/${id}`);
                setCalendars(calendars.filter(c => c.id !== id));
            } catch (err) {
                setError('Erreur lors de la suppression');
            }
        }
    };

    const handleCancelReservation = async (id) => {
        if (window.confirm('Êtes-vous sûr de vouloir annuler cette réservation?')) {
            try {
                const response = await api.post(`/reservations/cancel/${id}`);
                if (response.data.success) {
                    loadData();
                }
            } catch (err) {
                setError('Erreur lors de l\'annulation');
            }
        }
    };

    return (
        <div className="dashboard-page">
            <h1>Tableau de bord</h1>
            <p>Bienvenue, {user?.name}</p>

            {error && <div className="error-message">{error}</div>}

            <div className="tabs">
                <button 
                    className={tab === 'reservations' ? 'active' : ''}
                    onClick={() => setTab('reservations')}
                >
                    Mes réservations
                </button>
                <button 
                    className={tab === 'calendar' ? 'active' : ''}
                    onClick={() => setTab('calendar')}
                >
                    Calendriers synchronisés
                </button>
                <button 
                    className={tab === 'profile' ? 'active' : ''}
                    onClick={() => setTab('profile')}
                >
                    Mon profil
                </button>
            </div>

            {tab === 'reservations' && (
                <div className="tab-content">
                    <h2>Mes réservations</h2>
                    {reservations.length === 0 ? (
                        <p>Aucune réservation</p>
                    ) : (
                        <div className="reservations-list">
                            {reservations.map(res => (
                                <div key={res.id} className="reservation-card">
                                    <h3>{res.room_name}</h3>
                                    <p><strong>Date:</strong> {res.reservation_date}</p>
                                    <p><strong>Heure:</strong> {res.start_time} - {res.end_time}</p>
                                    <p><strong>Statut:</strong> {res.status}</p>
                                    {res.status === 'confirmed' && (
                                        <button onClick={() => handleCancelReservation(res.id)}>
                                            Annuler
                                        </button>
                                    )}
                                </div>
                            ))}
                        </div>
                    )}
                </div>
            )}

            {tab === 'calendar' && (
                <div className="tab-content">
                    <h2>Calendriers synchronisés</h2>
                    <form onSubmit={handleAddCalendar} className="calendar-form">
                        <div className="form-group">
                            <label>Nom du calendrier</label>
                            <input
                                type="text"
                                value={calendarName}
                                onChange={(e) => setCalendarName(e.target.value)}
                                required
                            />
                        </div>
                        <div className="form-group">
                            <label>URL du calendrier (format iCal)</label>
                            <input
                                type="url"
                                value={calendarUrl}
                                onChange={(e) => setCalendarUrl(e.target.value)}
                                placeholder="https://example.com/calendar.ics"
                                required
                            />
                        </div>
                        <button type="submit">Ajouter un calendrier</button>
                    </form>

                    {calendars.length === 0 ? (
                        <p>Aucun calendrier synchronisé</p>
                    ) : (
                        <div className="calendars-list">
                            {calendars.map(cal => (
                                <div key={cal.id} className="calendar-card">
                                    <h3>{cal.name}</h3>
                                    <p><small>{cal.url}</small></p>
                                    <div className="calendar-actions">
                                        <button onClick={() => handleSyncCalendar(cal.id)}>
                                            Synchroniser
                                        </button>
                                        <button 
                                            onClick={() => handleDeleteCalendar(cal.id)}
                                            className="delete-btn"
                                        >
                                            Supprimer
                                        </button>
                                    </div>
                                </div>
                            ))}
                        </div>
                    )}
                </div>
            )}

            {tab === 'profile' && <ProfileTab />}
        </div>
    );
}

function ProfileTab() {
    const { user } = useContext(AuthContext);
    const [billingName, setBillingName] = useState(user?.billing_name || '');
    const [billingAddress, setBillingAddress] = useState(user?.billing_address || '');
    const [cardToken, setCardToken] = useState(user?.card_token || '');
    const [loading, setLoading] = useState(false);
    const [message, setMessage] = useState('');

    const handleUpdateBilling = async (e) => {
        e.preventDefault();
        setLoading(true);
        setMessage('');

        try {
            const response = await api.put('/auth/update-billing', {
                billing_name: billingName,
                billing_address: billingAddress,
                card_token: cardToken
            });

            if (response.data.success) {
                setMessage('Informations de facturation mises à jour');
            }
        } catch (err) {
            setMessage(err.response?.data?.message || 'Erreur lors de la mise à jour');
        } finally {
            setLoading(false);
        }
    };

    return (
        <div className="profile-tab">
            <h2>Informations de facturation</h2>
            {message && <div className="message">{message}</div>}
            <form onSubmit={handleUpdateBilling}>
                <div className="form-group">
                    <label>Nom</label>
                    <input
                        type="text"
                        value={billingName}
                        onChange={(e) => setBillingName(e.target.value)}
                    />
                </div>
                <div className="form-group">
                    <label>Adresse</label>
                    <textarea
                        value={billingAddress}
                        onChange={(e) => setBillingAddress(e.target.value)}
                    ></textarea>
                </div>
                <div className="form-group">
                    <label>Token de carte</label>
                    <input
                        type="text"
                        value={cardToken}
                        onChange={(e) => setCardToken(e.target.value)}
                        placeholder="****"
                    />
                </div>
                <button type="submit" disabled={loading}>
                    {loading ? 'Mise à jour...' : 'Mettre à jour'}
                </button>
            </form>
        </div>
    );
}

export default Dashboard;
