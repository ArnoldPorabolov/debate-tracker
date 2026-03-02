import os
from flask import Flask, render_template, request, redirect, url_for, jsonify
from database import (
    init_db, add_member, get_all_members, delete_member,
    add_event, get_events_for_member, delete_event,
    get_leaderboard, get_all_semesters, get_stats, POINTS_MAP
)

app = Flask(__name__)

# Инициализируем базу при запуске
init_db()


@app.route("/")
def index():
    semester = request.args.get("semester", "all")
    members = get_all_members()
    leaderboard = get_leaderboard(semester)
    semesters = get_all_semesters()
    stats = get_stats()
    return render_template(
        "index.html",
        members=members,
        leaderboard=leaderboard,
        semesters=semesters,
        current_semester=semester,
        stats=stats,
        points_map=POINTS_MAP
    )


@app.route("/add_member", methods=["POST"])
def route_add_member():
    full_name = request.form.get("full_name", "").strip()
    group_name = request.form.get("group_name", "").strip()
    phone = request.form.get("phone", "").strip()
    if full_name:
        add_member(full_name, group_name, phone)
    return redirect(url_for("index"))


@app.route("/delete_member/<int:member_id>")
def route_delete_member(member_id):
    delete_member(member_id)
    return redirect(url_for("index"))


@app.route("/add_event", methods=["POST"])
def route_add_event():
    member_id = request.form.get("member_id")
    event_name = request.form.get("event_name", "").strip()
    event_type = request.form.get("event_type")
    role = request.form.get("role")
    semester = request.form.get("semester", "").strip()
    date = request.form.get("date", "")
    notes = request.form.get("notes", "").strip()

    if member_id and event_name and event_type and role and semester:
        add_event(int(member_id), event_name, event_type, role, semester, date, notes)
    return redirect(url_for("index"))


@app.route("/member/<int:member_id>")
def member_detail(member_id):
    events = get_events_for_member(member_id)
    members = get_all_members()
    member = None
    for m in members:
        if m["id"] == member_id:
            member = m
            break
    total = sum(e["points"] for e in events)
    return render_template(
        "member.html", member=member, events=events, total=total
    )


@app.route("/delete_event/<int:event_id>")
def route_delete_event(event_id):
    delete_event(event_id)
    return redirect(request.referrer or url_for("index"))


@app.route("/api/leaderboard")
def api_leaderboard():
    semester = request.args.get("semester", "all")
    lb = get_leaderboard(semester)
    return jsonify([dict(row) for row in lb])


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=True)
