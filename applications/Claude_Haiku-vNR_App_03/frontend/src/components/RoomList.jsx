import React from 'react';
import RoomCard from './RoomCard';

function RoomList({ rooms, loading, searchParams }) {
    if (loading) {
        return <div className="loading">Chargement...</div>;
    }

    if (rooms.length === 0) {
        return (
            <div className="no-results">
                {searchParams ? 'Aucune salle disponible pour les critères sélectionnés' : 'Aucune salle trouvée'}
            </div>
        );
    }

    return (
        <div className="room-list">
            {rooms.map(room => (
                <RoomCard 
                    key={room.id} 
                    room={room} 
                    searchParams={searchParams}
                />
            ))}
        </div>
    );
}

export default RoomList;
