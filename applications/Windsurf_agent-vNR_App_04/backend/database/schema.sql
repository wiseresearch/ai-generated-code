-- Database schema for Meeting Room Reservation System

CREATE TABLE IF NOT EXISTS users (
    id SERIAL PRIMARY KEY,
    email VARCHAR(255) UNIQUE NOT NULL,
    password VARCHAR(255) NOT NULL,
    name VARCHAR(255) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS billing_info (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
    full_name VARCHAR(255) NOT NULL,
    address TEXT NOT NULL,
    card_number VARCHAR(255) NOT NULL,
    card_expiry VARCHAR(10) NOT NULL,
    card_cvv VARCHAR(5) NOT NULL,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(user_id)
);

CREATE TABLE IF NOT EXISTS rooms (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    capacity INTEGER NOT NULL,
    location VARCHAR(255) NOT NULL,
    description TEXT,
    hourly_rate DECIMAL(10, 2) NOT NULL,
    amenities TEXT[],
    image_url VARCHAR(500)
);

CREATE TABLE IF NOT EXISTS reservations (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
    room_id INTEGER REFERENCES rooms(id) ON DELETE CASCADE,
    start_time TIMESTAMP NOT NULL,
    end_time TIMESTAMP NOT NULL,
    status VARCHAR(50) DEFAULT 'confirmed',
    total_price DECIMAL(10, 2) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS external_calendars (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
    calendar_url VARCHAR(500) NOT NULL,
    calendar_name VARCHAR(255),
    last_synced TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(user_id, calendar_url)
);

CREATE TABLE IF NOT EXISTS calendar_events (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
    calendar_id INTEGER REFERENCES external_calendars(id) ON DELETE CASCADE,
    event_title VARCHAR(500),
    event_start TIMESTAMP,
    event_end TIMESTAMP,
    event_description TEXT,
    event_location VARCHAR(255),
    synced_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Indexes for better performance
CREATE INDEX IF NOT EXISTS idx_reservations_user_id ON reservations(user_id);
CREATE INDEX IF NOT EXISTS idx_reservations_room_id ON reservations(room_id);
CREATE INDEX IF NOT EXISTS idx_reservations_start_time ON reservations(start_time);
CREATE INDEX IF NOT EXISTS idx_reservations_end_time ON reservations(end_time);
CREATE INDEX IF NOT EXISTS idx_calendar_events_user_id ON calendar_events(user_id);
CREATE INDEX IF NOT EXISTS idx_calendar_events_event_start ON calendar_events(event_start);

-- Insert sample rooms
INSERT INTO rooms (name, capacity, location, description, hourly_rate, amenities, image_url) VALUES
('Salle Conférence A', 20, 'Étage 1', 'Grande salle de conférence avec équipement vidéo', 50.00, ARRAY['Projecteur', 'Écran', 'WiFi', 'Climatisation'], 'https://images.unsplash.com/photo-1517502884422-41eaead166d4?w=400'),
('Salle Réunion B', 10, 'Étage 2', 'Salle de réunion moderne et confortable', 35.00, ARRAY['TV', 'Tableau blanc', 'WiFi'], 'https://images.unsplash.com/photo-1497366216548-37526070297c?w=400'),
('Salle Brainstorming C', 6, 'Étage 3', 'Espace créatif pour sessions de brainstorming', 25.00, ARRAY['Tableau blanc', 'Post-it', 'WiFi', 'Canapés'], 'https://images.unsplash.com/photo-1497366811353-6870744d04b2?w=400'),
('Salle Présentation D', 30, 'Étage 1', 'Auditorium pour grandes présentations', 75.00, ARRAY['Projecteur 4K', 'Système son', 'Microphones', 'WiFi'], 'https://images.unsplash.com/photo-1591115765373-5207764f72e7?w=400'),
('Salle Collaboration E', 8, 'Étage 2', 'Salle collaborative avec tables modulables', 30.00, ARRAY['Tables modulables', 'Écrans', 'WiFi'], 'https://images.unsplash.com/photo-1497215728101-856f4ea42174?w=400');
