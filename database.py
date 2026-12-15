import sqlite3

DB = "campus.db"


def get_db():
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    return con


def init_db():
    con = get_db()
    con.executescript("""
    CREATE TABLE IF NOT EXISTS events(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT NOT NULL,
        club TEXT NOT NULL,
        event_date TEXT NOT NULL,
        location TEXT NOT NULL,
        seats INTEGER NOT NULL);
    CREATE TABLE IF NOT EXISTS registrations(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        event_id INTEGER NOT NULL,
        name TEXT NOT NULL,
        student_id TEXT NOT NULL,
        email TEXT NOT NULL,
        UNIQUE(event_id, student_id));
    """)
    if con.execute("SELECT COUNT(*) FROM events").fetchone()[0] == 0:
        con.executemany(
            "INSERT INTO events(title, club, event_date, location, seats) VALUES(?,?,?,?,?)",
            [("Python Workshop", "Programming Club", "2027-01-12", "Lab 3", 30),
             ("Cybersecurity Awareness", "Cyber Club", "2027-01-19", "Hall A", 50),
             ("UI/UX Design Basics", "Design Club", "2027-01-26", "Room 204", 25)])
    con.commit()
    con.close()
