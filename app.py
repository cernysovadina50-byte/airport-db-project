from flask import Flask, render_template, send_file, request, redirect, url_for
import psycopg2
import report_gen

app = Flask(__name__)
DB_CONN = "dbname=airport_db user=di password=12345 host=localhost"

def get_db_connection():
    return psycopg2.connect(DB_CONN)

def get_tickets_data():
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("""
        SELECT t.ticket_id, p.full_name, f.flight_no, t.seat_no, t.price, t.status
        FROM tickets t
        JOIN passengers p ON t.passenger_id = p.passenger_id
        JOIN flights f ON t.flight_id = f.flight_id
        ORDER BY t.ticket_id;
    """)
    rows = cur.fetchall()
    cur.close()
    conn.close()
    return rows

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/flights')
def flights():
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("""
        SELECT f.flight_no, f.departure_airport, f.arrival_airport, 
               f.scheduled_departure, f.scheduled_arrival, f.status, a.model
        FROM flights f
        LEFT JOIN aircrafts a ON f.aircraft_code = a.aircraft_code
        ORDER BY f.scheduled_departure;
    """)
    rows = cur.fetchall()
    cur.close()
    conn.close()
    return render_template('flights.html', flights=rows)

@app.route('/tickets')
def tickets():
    rows = get_tickets_data()
    return render_template('tickets.html', tickets=rows)

@app.route('/download/pdf')
def download_pdf():
    rows = get_tickets_data()
    pdf_buffer = report_gen.generate_pdf(rows)
    return send_file(pdf_buffer, as_attachment=True, download_name='tickets_report.pdf', mimetype='application/pdf')

@app.route('/download/excel')
def download_excel():
    rows = get_tickets_data()
    excel_buffer = report_gen.generate_excel(rows)
    return send_file(excel_buffer, as_attachment=True, download_name='tickets_report.xlsx', mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')

@app.route('/add_passenger', methods=['GET', 'POST'])
def add_passenger():
    if request.method == 'POST':
        full_name = request.form['full_name']
        passport_no = request.form['passport_no']
        conn = get_db_connection()
        cur = conn.cursor()
        try:
            cur.execute("INSERT INTO passengers (full_name, passport_no) VALUES (%s, %s)", (full_name, passport_no))
            conn.commit()
        except Exception as e:
            conn.rollback()
            return f"Ошибка: {e}"
        finally:
            cur.close()
            conn.close()
        return redirect(url_for('passengers_list')) 
    return render_template('add_passenger.html')

@app.route('/passengers')
def passengers_list():
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("SELECT passenger_id, full_name, passport_no FROM passengers ORDER BY passenger_id;")
    rows = cur.fetchall()
    cur.close()
    conn.close()
    return render_template('passengers.html', passengers=rows)

@app.route('/add_flight', methods=['GET', 'POST'])
def add_flight():
    conn = get_db_connection()
    cur = conn.cursor()
    if request.method == 'POST':
        flight_no = request.form['flight_no']
        dep = request.form['departure_airport']
        arr = request.form['arrival_airport']
        dep_time = request.form['scheduled_departure']+ '+03:00'
        arr_time = request.form['scheduled_arrival']+ '+03:00'
        status = request.form['status']
        aircraft = request.form['aircraft_code']
        
        try:
            cur.execute("""
                INSERT INTO flights (flight_no, departure_airport, arrival_airport, 
                   scheduled_departure, scheduled_arrival, status, aircraft_code) 
                   VALUES (%s, %s, %s, %s, %s, %s, %s)
            """, (flight_no, dep, arr, dep_time, arr_time, status, aircraft))
            conn.commit()
        except Exception as e:
            conn.rollback()
            return f"Ошибка: {e}"
        finally:
            cur.close()
            conn.close()
        return redirect(url_for('flights'))
    
    cur.execute("SELECT airport_code, city FROM airports;")
    airports = cur.fetchall()
    cur.execute("SELECT aircraft_code, model FROM aircrafts;")
    aircrafts = cur.fetchall()
    cur.close()
    conn.close()
    return render_template('add_flight.html', airports=airports, aircrafts=aircrafts)

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0')
