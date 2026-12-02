import React, { useState, useEffect, useContext } from 'react';
import { AuthContext } from '../context/AuthContext';
import RoomList from '../components/RoomList';
import SearchForm from '../components/SearchForm';
import api from '../utils/api';
import '../styles/Search.css';

function Search() {
    const [rooms, setRooms] = useState([]);
    const [searchParams, setSearchParams] = useState(null);
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState('');
    const { user } = useContext(AuthContext);

    useEffect(() => {
        loadAllRooms();
    }, []);

    const loadAllRooms = async () => {
        setLoading(true);
        try {
            const response = await api.get('/rooms');
            if (response.data.success) {
                setRooms(response.data.data);
            }
        } catch (err) {
            setError('Erreur lors du chargement des salles');
        } finally {
            setLoading(false);
        }
    };

    const handleSearch = async (params) => {
        setSearchParams(params);
        setLoading(true);
        setError('');

        try {
            const response = await api.post('/rooms/available', params);
            if (response.data.success) {
                setRooms(response.data.data);
            }
        } catch (err) {
            setError('Erreur lors de la recherche');
        } finally {
            setLoading(false);
        }
    };

    return (
        <div className="search-page">
            <h1>Rechercher une salle</h1>
            <SearchForm onSearch={handleSearch} />
            {error && <div className="error-message">{error}</div>}
            <RoomList rooms={rooms} loading={loading} searchParams={searchParams} />
        </div>
    );
}

export default Search;
