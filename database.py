import sqlite3
from datetime import datetime

DB_NAME = "tracker.db"


def get_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_connection()
    c = conn.cursor()

    c.execute("""
        CREATE TABLE IF NOT EXISTS members (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            full_name TEXT NOT NULL,
            group_name TEXT,
            phone TEXT,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)

    c.execute("""
        CREATE TABLE IF NOT EXISTS events (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            member_id INTEGER NOT NULL,
            event_name TEXT NOT NULL,
            event_type TEXT NOT NULL,
            role TEXT NOT NULL,
            points INTEGER NOT NULL,
            semester TEXT NOT NULL,
            date TEXT NOT NULL,
            notes TEXT,
            FOREIGN KEY (member_id) REFERENCES members(id)
        )
    """)

    conn.commit()
    conn.close()


POINTS_MAP = {
    ("debate", "speaker"):        25,
    ("debate", "participant"):    10,
    ("debate", "listener"):       3,

    ("conference", "speaker"):    30,
    ("conference", "co-author"):  20,
    ("conference", "participant"): 8,
    ("conference", "listener"):    3,

    ("tournament", "winner"):     50,
    ("tournament", "finalist"):   35,
    ("tournament", "participant"):15,

    ("seminar", "organizer"):     20,
    ("seminar", "speaker"):       15,
    ("seminar", "listener"):       3,

    ("other", "organizer"):       20,
    ("other", "speaker"):         15,
    ("other", "participant"):      8,
    ("other", "listener"):         2,
}


def get_points(event_type, role):
    return POINTS_MAP.get((event_type, role), 5)


def add_member(full_name, group_name="", phone=""):
    conn = get_connection()
    c = conn.cursor()
    c.execute(
        "INSERT INTO members (full_name, group_name, phone) VALUES (?, ?, ?)",
        (full_name, group_name, phone)
    )
    conn.commit()
    member_id = c.lastrowid
    conn.close()
    return member_id


def get_all_members():
    conn = get_connection()
    members = conn.execute("SELECT * FROM members ORDER BY full_name").fetchall()
    conn.close()
    return members


def delete_member(member_id):
    conn = get_connection()
    conn.execute("DELETE FROM events WHERE member_id = ?", (member_id,))
    conn.execute("DELETE FROM members WHERE id = ?", (member_id,))
    conn.commit()
    conn.close()


def add_event(member_id, event_name, event_type, role, semester, date, notes=""):
    points = get_points(event_type, role)
    conn = get_connection()
    conn.execute("""
        INSERT INTO events (member_id, event_name, event_type, role, points, semester, date, notes)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (member_id, event_name, event_type, role, points, semester, date, notes))
    conn.commit()
    conn.close()
    return points


def get_events_for_member(member_id):
    conn = get_connection()
    events = conn.execute(
        "SELECT * FROM events WHERE member_id = ? ORDER BY date DESC",
        (member_id,)
    ).fetchall()
    conn.close()
    return events


def delete_event(event_id):
    conn = get_connection()
    conn.execute("DELETE FROM events WHERE id = ?", (event_id,))
    conn.commit()
    conn.close()


def get_leaderboard(semester=None):
    conn = get_connection()
    if semester and semester != "all":
        rows = conn.execute("""
            SELECT m.id, m.full_name, m.group_name,
                   COALESCE(SUM(e.points), 0) as total_points,
                   COUNT(e.id) as event_count
            FROM members m
            LEFT JOIN events e ON m.id = e.member_id AND e.semester = ?
            GROUP BY m.id
            ORDER BY total_points DESC
        """, (semester,)).fetchall()
    else:
        rows = conn.execute("""
            SELECT m.id, m.full_name, m.group_name,
                   COALESCE(SUM(e.points), 0) as total_points,
                   COUNT(e.id) as event_count
            FROM members m
            LEFT JOIN events e ON m.id = e.member_id
            GROUP BY m.id
            ORDER BY total_points DESC
        """).fetchall()
    conn.close()
    return rows


def get_all_semesters():
    conn = get_connection()
    semesters = conn.execute(
        "SELECT DISTINCT semester FROM events ORDER BY semester DESC"
    ).fetchall()
    conn.close()
    return [s["semester"] for s in semesters]


def get_stats():
    conn = get_connection()
    total_members = conn.execute("SELECT COUNT(*) as c FROM members").fetchone()["c"]
    total_events = conn.execute("SELECT COUNT(*) as c FROM events").fetchone()["c"]
    total_points = conn.execute(
        "SELECT COALESCE(SUM(points), 0) as s FROM events"
    ).fetchone()["s"]

    type_stats = conn.execute("""
        SELECT event_type, COUNT(*) as cnt
        FROM events GROUP BY event_type ORDER BY cnt DESC
    """).fetchall()

    conn.close()
    return {
        "total_members": total_members,
        "total_events": total_events,
        "total_points": total_points,
        "type_stats": type_stats
    }
