CREATE EXTENSION IF NOT EXISTS "pgcrypto";

DROP TABLE IF EXISTS external_events;
DROP TABLE IF EXISTS external_calendars;
DROP TABLE IF EXISTS reservations;
DROP TABLE IF EXISTS billing_profiles;
DROP TABLE IF EXISTS rooms;
DROP TABLE IF EXISTS users;

CREATE TABLE users (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    email VARCHAR(255) NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    full_name VARCHAR(255) NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE rooms (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name VARCHAR(255) NOT NULL,
    location VARCHAR(255) NOT NULL,
    capacity INTEGER NOT NULL CHECK (capacity > 0),
    description TEXT NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE reservations (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    room_id UUID NOT NULL REFERENCES rooms(id) ON DELETE CASCADE,
    start_at TIMESTAMPTZ NOT NULL,
    end_at TIMESTAMPTZ NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CHECK (end_at > start_at)
);

CREATE INDEX reservations_room_time_idx ON reservations (room_id, start_at, end_at);
CREATE INDEX reservations_user_idx ON reservations (user_id);

CREATE TABLE billing_profiles (
    user_id UUID PRIMARY KEY REFERENCES users(id) ON DELETE CASCADE,
    billing_name VARCHAR(255) NOT NULL,
    billing_address TEXT NOT NULL,
    card_brand VARCHAR(50),
    card_last4 VARCHAR(4),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE external_calendars (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    source_url TEXT NOT NULL,
    last_synced_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    UNIQUE (user_id)
);

CREATE TABLE external_events (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    calendar_id UUID NOT NULL REFERENCES external_calendars(id) ON DELETE CASCADE,
    external_uid TEXT NOT NULL,
    title VARCHAR(255) NOT NULL,
    start_at TIMESTAMPTZ NOT NULL,
    end_at TIMESTAMPTZ NOT NULL,
    raw_payload JSONB NOT NULL DEFAULT '{}'::jsonb,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    UNIQUE (calendar_id, external_uid)
);

INSERT INTO rooms (name, location, capacity, description) VALUES
('Salle Fjord', 'Etage 2 - Bloc A', 6, 'Petite salle pour reunions rapides et visioconference.'),
('Salle Boreale', 'Etage 4 - Bloc B', 12, 'Salle moyenne avec ecran 4K et tableau intelligent.'),
('Salle Summit', 'Etage 7 - Bloc C', 20, 'Grande salle de presentation avec systeme audio integre.'),
('Studio Atelier', 'Rez-de-chaussee', 8, 'Salle creative pour ateliers collaboratifs.');

