CREATE TABLE IF NOT EXISTS users (
    id BIGSERIAL PRIMARY KEY,
    email TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    full_name TEXT NOT NULL,
    billing_name TEXT,
    billing_address TEXT,
    card_brand TEXT,
    card_last4 TEXT,
    card_exp_month INTEGER,
    card_exp_year INTEGER,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS rooms (
    id BIGSERIAL PRIMARY KEY,
    name TEXT NOT NULL,
    location TEXT NOT NULL,
    capacity INTEGER NOT NULL CHECK (capacity > 0),
    equipment TEXT[] NOT NULL DEFAULT '{}',
    hourly_rate NUMERIC(10, 2) NOT NULL DEFAULT 0,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS reservations (
    id BIGSERIAL PRIMARY KEY,
    user_id BIGINT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    room_id BIGINT NOT NULL REFERENCES rooms(id) ON DELETE CASCADE,
    title TEXT NOT NULL,
    starts_at TIMESTAMPTZ NOT NULL,
    ends_at TIMESTAMPTZ NOT NULL,
    status TEXT NOT NULL DEFAULT 'active' CHECK (status IN ('active', 'cancelled')),
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    cancelled_at TIMESTAMPTZ,
    CHECK (ends_at > starts_at)
);

CREATE INDEX IF NOT EXISTS idx_reservations_room_time
    ON reservations (room_id, starts_at, ends_at)
    WHERE status = 'active';

CREATE INDEX IF NOT EXISTS idx_reservations_user_time
    ON reservations (user_id, starts_at, ends_at)
    WHERE status = 'active';

CREATE TABLE IF NOT EXISTS calendar_sources (
    id BIGSERIAL PRIMARY KEY,
    user_id BIGINT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    name TEXT NOT NULL,
    url TEXT NOT NULL,
    last_synced_at TIMESTAMPTZ,
    last_error TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS external_events (
    id BIGSERIAL PRIMARY KEY,
    source_id BIGINT NOT NULL REFERENCES calendar_sources(id) ON DELETE CASCADE,
    user_id BIGINT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    uid TEXT NOT NULL,
    summary TEXT NOT NULL,
    starts_at TIMESTAMPTZ NOT NULL,
    ends_at TIMESTAMPTZ NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    UNIQUE (source_id, uid)
);

CREATE INDEX IF NOT EXISTS idx_external_events_user_time
    ON external_events (user_id, starts_at, ends_at);

INSERT INTO rooms (name, location, capacity, equipment, hourly_rate)
VALUES
    ('Salle Boreale', 'Etage 1 - Aile Nord', 6, ARRAY['Ecran 55 pouces', 'Tableau blanc', 'Visioconference'], 35.00),
    ('Salle Fjord', 'Etage 2 - Aile Est', 12, ARRAY['Projecteur', 'Pieuvre audio', 'Tableau blanc'], 55.00),
    ('Salle Epicure', 'Rez-de-chaussee', 4, ARRAY['Ecran tactile', 'Cafe'], 25.00),
    ('Auditorium Saguenay', 'Etage 3', 40, ARRAY['Scene', 'Micros', 'Regie video'], 140.00)
ON CONFLICT DO NOTHING;

