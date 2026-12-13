import psycopg2
from datetime import datetime

DB_CONN = "dbname=airport_db user=di password=12345 host=localhost"

try:
    conn = psycopg2.connect(DB_CONN)
    cur = conn.cursor()
    print("Подключение к БД успешно!")

    airports = [
        ('SVO', 'Москва', 'Шереметьево'),
        ('LED', 'Санкт-Петербург', 'Пулково'),
        ('AER', 'Сочи', 'Адлер'),
        ('KZN', 'Казань', 'Казань'),
        ('OVB', 'Новосибирск', 'Толмачёво')
    ]
    cur.executemany(
        "INSERT INTO airports (airport_code, city, airport_name) VALUES (%s, %s, %s) ON CONFLICT DO NOTHING",
        airports
    )

    aircrafts = [
        ('A32', 'Airbus A320', 180),
        ('B73', 'Boeing 737-800', 189),
        ('SU9', 'Sukhoi Superjet 100', 98),
        ('B77', 'Boeing 777-300ER', 402)
    ]
    cur.executemany(
        "INSERT INTO aircrafts (aircraft_code, model, capacity) VALUES (%s, %s, %s) ON CONFLICT DO NOTHING",
        aircrafts
    )

    passengers = [
        ('Иванов Иван Иванович', '4512 123456'),
        ('Петрова Анна Сергеевна', '4613 654321'),
        ('Сидоров Алексей Владимирович', '4714 111222'),
        ('Кузнецова Мария Павловна', '4815 333444'),
        ('Смирнов Дмитрий Николаевич', '4916 555666'),
        ('Васильева Елена Дмитриевна', '4021 777888'),
        ('Морозов Артем Андреевич', '4122 999000'),
        ('Новиков Павел Олегович', '4223 121212')
    ]
    cur.executemany(
        "INSERT INTO passengers (full_name, passport_no) VALUES (%s, %s) ON CONFLICT DO NOTHING",
        passengers
    )

    flights = [
        ('SU100', 'SVO', 'LED', datetime(2026, 12, 10, 8, 0), datetime(2026, 12, 10, 9, 30), 'scheduled', 'A32'),
        ('SU101', 'LED', 'SVO', datetime(2026, 12, 10, 11, 0), datetime(2026, 12, 10, 12, 30), 'scheduled', 'A32'),
        ('SU200', 'SVO', 'AER', datetime(2026, 12, 11, 14, 0), datetime(2026, 12, 11, 16, 45), 'departed', 'B73'),
        ('SU201', 'AER', 'SVO', datetime(2026, 12, 11, 18, 0), datetime(2026, 12, 11, 20, 45), 'scheduled', 'B73'),
        ('SU300', 'SVO', 'KZN', datetime(2026, 12, 12, 9, 15), datetime(2026, 12, 12, 10, 45), 'scheduled', 'SU9'),
        ('SU301', 'KZN', 'SVO', datetime(2026, 12, 12, 13, 30), datetime(2026, 12, 12, 15, 0), 'cancelled', 'SU9'),
        ('SU400', 'SVO', 'OVB', datetime(2026, 12, 13, 20, 0), datetime(2026, 12, 14, 3, 30), 'scheduled', 'B77'),
        ('SU401', 'OVB', 'SVO', datetime(2026, 12, 15, 7, 0), datetime(2026, 12, 15, 8, 30), 'scheduled', 'B77')
    ]

    flight_ids = []
    for f in flights:
        cur.execute(
            """INSERT INTO flights (flight_no, departure_airport, arrival_airport, 
               scheduled_departure, scheduled_arrival, status, aircraft_code) 
               VALUES (%s, %s, %s, %s, %s, %s, %s) RETURNING flight_id""",
            f
        )
        flight_ids.append(cur.fetchone()[0])

    tickets = [
        (1, flight_ids[0], '12A', 5500.00, 'paid'),
        (2, flight_ids[0], '12B', 5500.00, 'paid'),
        (3, flight_ids[0], '14C', 5200.00, 'booked'),
        (1, flight_ids[2], '5A', 8900.00, 'paid'),
        (4, flight_ids[2], '5B', 8900.00, 'paid'),
        (5, flight_ids[3], '10A', 7600.00, 'booked'),
        (6, flight_ids[4], '3A', 3400.00, 'paid'),
        (7, flight_ids[6], '22F', 12500.00, 'booked'),
        (8, flight_ids[6], '23A', 12500.00, 'paid'),
        (2, flight_ids[7], '8C', 11000.00, 'cancelled')
    ]
    cur.executemany(
        """INSERT INTO tickets (passenger_id, flight_id, seat_no, price, status) 
           VALUES (%s, %s, %s, %s, %s)""",
        tickets
    )

    conn.commit()
    print(f"Успешно добавлено: {len(airports)} аэропортов, {len(aircrafts)} самолетов, "
          f"{len(passengers)} пассажиров, {len(flights)} рейсов и {len(tickets)} билетов.")

except Exception as e:
    print("Ошибка:", e)
    conn.rollback()
finally:
    if conn:
        cur.close()
        conn.close()
        print("Соединение с БД закрыто.")
