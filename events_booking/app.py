from flask import Flask, render_template, request, jsonify, redirect, url_for, flash
import pyodbc

app = Flask(__name__)
app.secret_key = "eventsbooking2024"


CONN_STR = (
    "DRIVER={ODBC Driver 17 for SQL Server};"
    "SERVER=localhost;"
    "DATABASE=EventsBookingdb;" 
    "Trusted_Connection=yes;"
)

def get_db():
    try:
        conn = pyodbc.connect(CONN_STR)
        return conn
    except Exception as e:
        print("DB Connection Error:", e)
        return None

def query(sql, params=(), fetch="all", commit=False):
    conn = get_db()
    if conn is None:
        return None
    try:
        cur = conn.cursor()
        cur.execute(sql, params)
        if commit:
            conn.commit()
            return cur.rowcount
        if fetch == "one":
            row = cur.fetchone()
            if row is None:
                return None
            cols = [col[0] for col in cur.description]
            return dict(zip(cols, row))
        rows = cur.fetchall()
        cols = [col[0] for col in cur.description]
        return [dict(zip(cols, row)) for row in rows]
    except Exception as e:
        print("Query Error:", e)
        if commit:
            conn.rollback()
        return None
    finally:
        conn.close()

def safe_max(table, column):
    result = query(f"SELECT ISNULL(MAX({column}), 0) AS m FROM {table}", fetch="one")
    if result is None:
        return 0
    return int(result.get("m", 0))

@app.route("/")
def index():
    events = query("SELECT * FROM Events ORDER BY event_date ASC") or []
    return render_template("index.html", events=events)

@app.route("/events")
def events():
    all_events = query("SELECT * FROM Events ORDER BY event_date ASC") or []
    return render_template("events.html", events=all_events)

@app.route("/events/add", methods=["GET", "POST"])
def add_event():
    if request.method == "POST":
        name  = request.form["event_name"].strip()
        date  = request.form["event_date"]
        venue = request.form["venue"].strip()
        seats = int(request.form["total_seats"])

        eid = safe_max("Events", "event_id") + 1
        query(
            "INSERT INTO Events (event_id, event_name, event_date, venue, total_seats) VALUES (?,?,?,?,?)",
            (eid, name, date, venue, seats), commit=True
        )

        next_sid = safe_max("Seat", "seat_id") + 1
        for i in range(1, seats + 1):
            if i <= 26:   label = f"A{i}"
            elif i <= 52: label = f"B{i-26}"
            elif i <= 78: label = f"C{i-52}"
            else:         label = f"D{i-78}"
            query(
                "INSERT INTO Seat (seat_id, event_id, seat_number, status) VALUES (?,?,?,'Available')",
                (next_sid, eid, label), commit=True
            )
            next_sid += 1

        flash(f"Event '{name}' created with {seats} seats!", "success")
        return redirect(url_for("events"))
    return render_template("add_event.html")

@app.route("/events/delete/<int:eid>", methods=["POST"])
def delete_event(eid):
    query("DELETE FROM Events WHERE event_id=?", (eid,), commit=True)
    flash("Event deleted.", "warning")
    return redirect(url_for("events"))

@app.route("/seats/<int:eid>")
def seats(eid):
    event     = query("SELECT * FROM Events WHERE event_id=?", (eid,), fetch="one")
    seat_list = query("SELECT * FROM Seat WHERE event_id=? ORDER BY seat_number", (eid,)) or []
    stats = {
        "total":     len(seat_list),
        "available": sum(1 for s in seat_list if s["status"] == "Available"),
        "booked":    sum(1 for s in seat_list if s["status"] == "Booked"),
    }
    return render_template("seats.html", event=event, seats=seat_list, stats=stats)

@app.route("/book", methods=["GET", "POST"])
def book():
    events_list = query("SELECT * FROM Events ORDER BY event_date") or []
    if request.method == "POST":
        eid       = int(request.form["event_id"])
        sid       = int(request.form["seat_id"])
        user_name = request.form["user_name"].strip()

        seat = query("SELECT * FROM Seat WHERE seat_id=?", (sid,), fetch="one")
        if seat is None or seat["status"] != "Available":
            flash("Sorry, that seat is no longer available!", "danger")
            return redirect(url_for("book"))

        bid = safe_max("Bookings", "booking_id") + 1
        query(
            "INSERT INTO Bookings (booking_id, event_id, seat_id, user_name) VALUES (?,?,?,?)",
            (bid, eid, sid, user_name), commit=True
        )
        query("UPDATE Seat SET status='Booked' WHERE seat_id=?", (sid,), commit=True)
        flash(f"Booking confirmed! {user_name} — Seat {seat['seat_number']}", "success")
        return redirect(url_for("bookings"))
    return render_template("book.html", events=events_list)

@app.route("/cancel/<int:bid>", methods=["POST"])
def cancel_booking(bid):
    booking = query("SELECT * FROM Bookings WHERE booking_id=?", (bid,), fetch="one")
    if booking:
        query("UPDATE Seat SET status='Available' WHERE seat_id=?", (booking["seat_id"],), commit=True)
        query("DELETE FROM Bookings WHERE booking_id=?", (bid,), commit=True)
        flash("Booking cancelled. Seat is now available again.", "warning")
    return redirect(url_for("bookings"))

@app.route("/bookings")
def bookings():
    rows = query("""
        SELECT b.booking_id, b.user_name, b.booking_time,
               e.event_name, e.venue, e.event_date,
               s.seat_number
        FROM Bookings b
        JOIN Events e ON b.event_id = e.event_id
        JOIN Seat   s ON b.seat_id  = s.seat_id
        ORDER BY b.booking_time DESC
    """) or []
    return render_template("bookings.html", bookings=rows)

@app.route("/dashboard")
def dashboard():
    def count(sql):
        r = query(sql, fetch="one")
        if r is None: return 0
        val = list(r.values())[0]
        return int(val) if val is not None else 0

    total_events   = count("SELECT COUNT(*)         AS c FROM Events")
    total_bookings = count("SELECT COUNT(*)         AS c FROM Bookings")
    total_seats    = count("SELECT ISNULL(SUM(total_seats),0) AS c FROM Events")
    avail_seats    = count("SELECT COUNT(*) AS c FROM Seat WHERE status='Available'")
    booked_seats   = count("SELECT COUNT(*) AS c FROM Seat WHERE status='Booked'")

    recent = query("""
        SELECT TOP 5 b.user_name, e.event_name, s.seat_number, b.booking_time
        FROM Bookings b
        JOIN Events e ON b.event_id = e.event_id
        JOIN Seat   s ON b.seat_id  = s.seat_id
        ORDER BY b.booking_time DESC
    """) or []

    return render_template("dashboard.html",
        total_events=total_events, total_bookings=total_bookings,
        total_seats=total_seats,   avail_seats=avail_seats,
        booked_seats=booked_seats, recent=recent)

@app.route("/api/seats/<int:eid>")
def api_seats(eid):
    rows = query(
        "SELECT seat_id, seat_number, status FROM Seat WHERE event_id=? ORDER BY seat_number",
        (eid,)
    ) or []
    return jsonify(rows)

if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)
