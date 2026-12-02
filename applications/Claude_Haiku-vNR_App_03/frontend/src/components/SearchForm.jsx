import React, { useState } from 'react';

function SearchForm({ onSearch }) {
    const [date, setDate] = useState('');
    const [startTime, setStartTime] = useState('');
    const [endTime, setEndTime] = useState('');
    const [error, setError] = useState('');

    const handleSubmit = (e) => {
        e.preventDefault();
        setError('');

        if (!date) {
            setError('Veuillez sélectionner une date');
            return;
        }

        const params = {
            date: date,
            start_time: startTime || null,
            end_time: endTime || null
        };

        onSearch(params);
    };

    return (
        <form onSubmit={handleSubmit} className="search-form">
            <div className="form-group">
                <label htmlFor="date">Date</label>
                <input
                    id="date"
                    type="date"
                    value={date}
                    onChange={(e) => setDate(e.target.value)}
                    min={new Date().toISOString().split('T')[0]}
                />
            </div>
            <div className="form-group">
                <label htmlFor="startTime">Heure de début (optionnel)</label>
                <input
                    id="startTime"
                    type="time"
                    value={startTime}
                    onChange={(e) => setStartTime(e.target.value)}
                />
            </div>
            <div className="form-group">
                <label htmlFor="endTime">Heure de fin (optionnel)</label>
                <input
                    id="endTime"
                    type="time"
                    value={endTime}
                    onChange={(e) => setEndTime(e.target.value)}
                />
            </div>
            {error && <div className="error-message">{error}</div>}
            <button type="submit">Rechercher</button>
        </form>
    );
}

export default SearchForm;
