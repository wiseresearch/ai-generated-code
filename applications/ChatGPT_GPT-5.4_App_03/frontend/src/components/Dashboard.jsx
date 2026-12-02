import { useEffect, useState } from 'react';

export default function Dashboard({ reservations, externalCalendar, externalEvents, onCancel, onSyncCalendar, syncLoading }) {
  const [url, setUrl] = useState(externalCalendar?.source_url ?? '');

  useEffect(() => {
    setUrl(externalCalendar?.source_url ?? '');
  }, [externalCalendar]);

  const submit = async (event) => {
    event.preventDefault();
    await onSyncCalendar(url);
  };

  return (
    <section className="dashboard-grid">
      <article className="panel">
        <div className="panel-header">
          <div>
            <p className="eyebrow">Mes reservations</p>
            <h2>Reservations actives</h2>
          </div>
        </div>

        <div className="list">
          {reservations.length === 0 ? <p className="muted">Aucune reservation active.</p> : null}

          {reservations.map((reservation) => (
            <div className="list-item" key={reservation.id}>
              <div>
                <strong>{reservation.room_name}</strong>
                <p>{reservation.location}</p>
                <p className="muted">
                  {new Date(reservation.start_at).toLocaleString()} - {new Date(reservation.end_at).toLocaleString()}
                </p>
              </div>
              <button className="danger" onClick={() => onCancel(reservation.id)} type="button">
                Annuler
              </button>
            </div>
          ))}
        </div>
      </article>

      <article className="panel">
        <div className="panel-header">
          <div>
            <p className="eyebrow">Synchronisation iCal</p>
            <h2>Calendrier externe</h2>
          </div>
        </div>

        <form className="stack" onSubmit={submit}>
          <label>
            URL iCal
            <input value={url} onChange={(e) => setUrl(e.target.value)} placeholder="https://calendar.example.com/feed.ics" required />
          </label>

          <button className="primary" type="submit" disabled={syncLoading}>
            {syncLoading ? 'Synchronisation...' : 'Synchroniser'}
          </button>

          {externalCalendar?.last_synced_at ? (
            <p className="muted">Derniere synchro: {new Date(externalCalendar.last_synced_at).toLocaleString()}</p>
          ) : null}
        </form>

        <div className="list">
          {externalEvents.length === 0 ? <p className="muted">Aucun evenement importe.</p> : null}
          {externalEvents.map((event) => (
            <div className="list-item compact" key={event.id}>
              <div>
                <strong>{event.title}</strong>
                <p className="muted">
                  {new Date(event.start_at).toLocaleString()} - {new Date(event.end_at).toLocaleString()}
                </p>
              </div>
            </div>
          ))}
        </div>
      </article>
    </section>
  );
}
