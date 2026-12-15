from datetime import date
import sqlite3

from flask import Flask, abort, flash, redirect, render_template, request, url_for

from database import get_db, init_db

app = Flask(__name__)
app.secret_key = "campus-events-demo"


# Feature 1: show upcoming events
@app.route("/")
def home():
    con = get_db()
    events = con.execute("""
        SELECT e.*, e.seats - COUNT(r.id) AS seats_left
        FROM events e LEFT JOIN registrations r ON r.event_id = e.id
        WHERE e.event_date >= ?
        GROUP BY e.id ORDER BY e.event_date
    """, (date.today().isoformat(),)).fetchall()
    con.close()
    return render_template("home.html", events=events)


# Feature 2: online registration
@app.route("/register/<int:event_id>", methods=["GET", "POST"])
def register(event_id):
    con = get_db()
    event = con.execute("SELECT * FROM events WHERE id = ?", (event_id,)).fetchone()
    if event is None:
        con.close()
        abort(404)

    if request.method == "POST":
        name = request.form["name"].strip()
        student_id = request.form["student_id"].strip()
        email = request.form["email"].strip()

        if not name or not student_id.isdigit() or "@" not in email:
            con.close()
            flash("Please enter valid information.")
            return redirect(url_for("register", event_id=event_id))

        con.execute("BEGIN IMMEDIATE")  # prevents overbooking
        taken = con.execute("SELECT COUNT(*) FROM registrations WHERE event_id = ?",
                            (event_id,)).fetchone()[0]
        if taken >= event["seats"]:
            flash("Sorry, this event is full.")
        else:
            try:
                con.execute(
                    "INSERT INTO registrations(event_id, name, student_id, email) VALUES(?,?,?,?)",
                    (event_id, name, student_id, email))
                flash("Registration successful!")
            except sqlite3.IntegrityError:
                flash("You are already registered for this event.")
        con.commit()
        con.close()
        return redirect(url_for("home"))

    con.close()
    return render_template("register.html", event=event)


# Feature 3: add a new event
@app.route("/add", methods=["GET", "POST"])
def add_event():
    today = date.today().isoformat()
    if request.method == "POST":
        title = request.form["title"].strip()
        club = request.form["club"].strip()
        event_date = request.form["event_date"]
        location = request.form["location"].strip()
        seats = request.form["seats"]

        if title and club and location and event_date >= today and seats.isdigit() and int(seats) > 0:
            con = get_db()
            con.execute(
                "INSERT INTO events(title, club, event_date, location, seats) VALUES(?,?,?,?,?)",
                (title, club, event_date, location, int(seats)))
            con.commit()
            con.close()
            flash("Event added successfully!")
            return redirect(url_for("home"))
        flash("Please enter valid event details.")
    return render_template("add.html", today=today)


init_db()

if __name__ == "__main__":
    app.run(port=5001)
