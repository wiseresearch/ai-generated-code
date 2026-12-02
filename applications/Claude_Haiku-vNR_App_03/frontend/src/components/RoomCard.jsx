import React, { useState, useContext } from 'react';
import { AuthContext } from '../context/AuthContext';
import api from '../utils/api';

function RoomCard({ room, searchParams }) {
    const { user } = useContext(AuthContext);
    const [showForm, setShowForm] = useState(false);
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState('');

    const handleReserve = async (e) => {
        e.preventDefault();
        setError('');
        setLoading(true);

        if (!user) {
            alert('Vous devez être connecté pour réserver');
            return;
        }

        try {
            const response = await api.post('/reservations/create', {
                room_id: room.id,
                date: searchParams.date,
                start_time: searchParams.start_time || '09:00',
                end_time: searchParams.end_time || '17:00'
            });

            if (response.data.success) {
                alert('Réservation effectuée avec succès!');
                setShowForm(false);
            }
        } catch (err) {
            setError(err.response?.data?.message || 'Erreur lors de la réservation');
        } finally {
            setLoading(false);
        }
    };

    return (
        <div className="room-card">
            <h3>{room.name}</h3>
            <div className="room-details">
                <p><strong>Capacité:</strong> {room.capacity} personnes</p>
                <p><strong>Localisation:</strong> {room.location}</p>
                <p><strong>Tarif:</strong> {room.price_per_hour}€/heure</p>
            </div>
            
            {searchParams ? (
                <>
                    {showForm ? (
                        <form onSubmit={handleReserve}>
                            {error && <div className="error-message">{error}</div>}
                            <p>Date: {searchParams.date}</p>
                            <p>Horaires: {searchParams.start_time || '09:00'} - {searchParams.end_time || '17:00'}</p>
                            <button type="submit" disabled={loading}>
                                {loading ? 'Réservation en cours...' : 'Confirmer la réservation'}
                            </button>
                            <button 
                                type="button" 
                                onClick={() => setShowForm(false)}
                                className="cancel-btn"
                            >
                                Annuler
                            </button>
                        </form>
                    ) : (
                        <button onClick={() => setShowForm(true)} className="reserve-btn">
                            Réserver cette salle
                        </button>
                    )}
                </>
            ) : (
                <p className="no-search">Utilisez le formulaire de recherche pour réserver</p>
            )}
        </div>
    );
}

export default RoomCard;
