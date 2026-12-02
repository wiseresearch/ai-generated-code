import { useState } from 'react';

function toLocalInputValue(date) {
  const pad = (value) => `${value}`.padStart(2, '0');
  return `${date.getFullYear()}-${pad(date.getMonth() + 1)}-${pad(date.getDate())}T${pad(date.getHours())}:${pad(date.getMinutes())}`;
}

export default function RoomSearch({ rooms, onSearch, onReserve, loading, canReserve }) {
  const now = new Date();
  const later = new Date(now.getTime() + 60 * 60 * 1000);
  const [start, setStart] = useState(toLocalInputValue(now));
  const [end, setEnd] = useState(toLocalInputValue(later));

  const submit = async (event) => {
    event.preventDefault();
    await onSearch(start, end);
  };

  return (
    <section className="panel">
      <div className="panel-header">
        <div>
          <p className="eyebrow">Recherche</p>
          <h2>Salles disponibles</h2>
        </div>
      </div>

      <form className="search-grid" onSubmit={submit}>
        <label>
          Debut
          <input type="datetime-local" value={start} onChange={(e) => setStart(e.target.value)} required />
        </label>

        <label>
          Fin
          <input type="datetime-local" value={end} onChange={(e) => setEnd(e.target.value)} required />
        </label>

        <button type="submit" className="primary" disabled={loading}>
          {loading ? 'Recherche...' : 'Trouver une salle'}
        </button>
      </form>

      <div className="room-grid">
        {rooms.length === 0 ? <p className="muted">Aucune salle disponible pour ce creneau.</p> : null}

        {rooms.map((room) => (
          <article className="room-card" key={room.id}>
            <div className="room-badge">{room.capacity} places</div>
            <h3>{room.name}</h3>
            <p>{room.location}</p>
            <p className="muted">{room.description}</p>
            {canReserve ? (
              <button
                className="secondary"
                onClick={() => onReserve({ roomId: room.id, startAt: new Date(start).toISOString(), endAt: new Date(end).toISOString() })}
                type="button"
              >
                Reserver
              </button>
            ) : (
              <p className="muted">Connectez-vous pour reserver.</p>
            )}
          </article>
        ))}
      </div>
    </section>
  );
}

