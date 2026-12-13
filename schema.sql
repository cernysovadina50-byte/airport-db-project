
CREATE TABLE airports (
    airport_code CHAR(3) PRIMARY KEY,
    city         VARCHAR(100) NOT NULL,
    airport_name VARCHAR(200) NOT NULL
);

CREATE TABLE aircrafts (
    aircraft_code CHAR(3) PRIMARY KEY,
    model         VARCHAR(100) NOT NULL,
    capacity      INTEGER NOT NULL CHECK (capacity > 0)
);

CREATE TABLE flights (
    flight_id            BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    flight_no            VARCHAR(10) NOT NULL,
    departure_airport    CHAR(3) NOT NULL REFERENCES airports(airport_code),
    arrival_airport      CHAR(3) NOT NULL REFERENCES airports(airport_code),
    scheduled_departure  TIMESTAMP NOT NULL,
    scheduled_arrival    TIMESTAMP NOT NULL,
    status               VARCHAR(20) NOT NULL DEFAULT 'scheduled'
                         CHECK (status IN ('scheduled', 'departed', 'arrived', 'cancelled')),
    aircraft_code        CHAR(3) REFERENCES aircrafts(aircraft_code),
    CONSTRAINT chk_flight_airports CHECK (departure_airport <> arrival_airport),
    CONSTRAINT chk_flight_time CHECK (scheduled_arrival > scheduled_departure)
);

CREATE TABLE passengers (
    passenger_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    full_name    VARCHAR(200) NOT NULL,
    passport_no  VARCHAR(20) UNIQUE NOT NULL
     CHECK (passport_no ~ '^[0-9]{4} [0-9]{6}$')
);

CREATE TABLE tickets (
    ticket_id    BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    passenger_id BIGINT NOT NULL REFERENCES passengers(passenger_id),
    flight_id    BIGINT NOT NULL REFERENCES flights(flight_id),
    seat_no      VARCHAR(5) NOT NULL,
    price        NUMERIC(10, 2) NOT NULL CHECK (price > 0),
    status       VARCHAR(20) NOT NULL DEFAULT 'booked'
                 CHECK (status IN ('booked', 'paid', 'cancelled')),
    UNIQUE (flight_id, seat_no)
);
