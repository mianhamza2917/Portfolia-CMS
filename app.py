"""
Portfolia - Headless CMS for developer portfolios.
Flask REST API + admin panel with customizable themes and project management.
"""

import sqlite3
import json
from flask import Flask, render_template, request, redirect, url_for, flash, jsonify

app = Flask(__name__)
app.secret_key = "portfolia-secret-2024"
DB_PATH = "portfolia.db"

THEMES = {
    "dark": {"bg": "#0f172a", "card": "#1e293b", "text": "#e2e8f0", "accent": "#3b82f6"},
    "light": {"bg": "#f8fafc", "card": "#ffffff", "text": "#1e293b", "accent": "#3b82f6"},
    "purple": {"bg": "#1a0b2e", "card": "#2d1b4e", "text": "#e2e8f0", "accent": "#8b5cf6"},
    "green": {"bg": "#0a1f0a", "card": "#1a3a1a", "text": "#e2e8f0", "accent": "#22c55e"},
    "ocean": {"bg": "#0c1a2e", "card": "#1a2f4e", "text": "#e2e8f0", "accent": "#06b6d4"},
    "sunset": {"bg": "#1e1a0e", "card": "#3a2f1a", "text": "#e2e8f0", "accent": "#f59e0b"},
    "rose": {"bg": "#1e0a14", "card": "#3a1a28", "text": "#e2e8f0", "accent": "#ec4899"},
    "matrix": {"bg": "#000000", "card": "#0a1a0a", "text": "#22c55e", "accent": "#22c55e"},
}


def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db()
    c = conn.cursor()
    c.execute("""CREATE TABLE IF NOT EXISTS profile (
        id INTEGER PRIMARY KEY, name TEXT, title TEXT, bio TEXT, email TEXT,
        github TEXT, linkedin TEXT, theme TEXT DEFAULT 'dark'
    )""")
    c.execute("""CREATE TABLE IF NOT EXISTS projects (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT, description TEXT, tech TEXT, url TEXT, image TEXT, featured INTEGER DEFAULT 0
    )""")
    c.execute("""CREATE TABLE IF NOT EXISTS skills (
        id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT, level INTEGER DEFAULT 50
    )""")
    if c.execute("SELECT COUNT(*) FROM profile").fetchone()[0] == 0:
        c.execute("INSERT INTO profile (name, title, bio, email, github, linkedin, theme) VALUES (?,?,?,?,?,?,?)",
                  ("Mian Hamza Waheed", "Associate Software Engineer & AI/ML Enthusiast",
                   "Passionate developer specializing in AI/ML, web development, and 3D experiences.",
                   "MianHamza2917@gmail.com", "https://github.com/mianhamza2917", "", "dark"))
    if c.execute("SELECT COUNT(*) FROM projects").fetchone()[0] == 0:
        projects = [
            ("SmartVision AI", "Real-time object detection system", "Python,TensorFlow,OpenCV", "https://github.com/mianhamza2917/SmartVision-AI", "https://images.unsplash.com/photo-1550751827-4bd374c3f58b?w=400", 1),
            ("NeuroChat AI", "NLP-powered chatbot", "Python,TensorFlow,NLTK", "https://github.com/mianhamza2917/NeuroChat-AI", "https://images.unsplash.com/photo-1531746790731-6c087fecd65a?w=400", 1),
            ("ShopSphere", "E-commerce platform", "React,Django,Python", "https://github.com/mianhamza2917/ShopSphere", "https://images.unsplash.com/photo-1556742049-0cfed4f6a45d?w=400", 0),
        ]
        for p in projects:
            c.execute("INSERT INTO projects (name, description, tech, url, image, featured) VALUES (?,?,?,?,?,?)", p)
    if c.execute("SELECT COUNT(*) FROM skills").fetchone()[0] == 0:
        skills = [("Python", 90), ("JavaScript", 85), ("React", 80), ("TensorFlow", 75), ("Three.js", 70), ("Flask", 85), ("SQL", 80), ("C++", 75)]
        for s in skills:
            c.execute("INSERT INTO skills (name, level) VALUES (?,?)", s)
    conn.commit()
    conn.close()


init_db()


@app.route("/api/profile")
def api_profile():
    conn = get_db()
    profile = conn.execute("SELECT * FROM profile WHERE id=1").fetchone()
    projects = conn.execute("SELECT * FROM projects ORDER BY featured DESC, id").fetchall()
    skills = conn.execute("SELECT * FROM skills ORDER BY level DESC").fetchall()
    conn.close()
    return jsonify({
        "profile": dict(profile) if profile else {},
        "projects": [dict(p) for p in projects],
        "skills": [dict(s) for s in skills],
        "theme": THEMES.get(profile["theme"] if profile else "dark", THEMES["dark"]),
    })


@app.route("/api/projects")
def api_projects():
    conn = get_db()
    projects = conn.execute("SELECT * FROM projects ORDER BY featured DESC, id").fetchall()
    conn.close()
    return jsonify([dict(p) for p in projects])


@app.route("/")
def admin():
    conn = get_db()
    profile = conn.execute("SELECT * FROM profile WHERE id=1").fetchone()
    projects = conn.execute("SELECT * FROM projects ORDER BY id DESC").fetchall()
    skills = conn.execute("SELECT * FROM skills ORDER BY level DESC").fetchall()
    conn.close()
    return render_template("admin.html", profile=profile, projects=projects, skills=skills, themes=THEMES)


@app.route("/update_profile", methods=["POST"])
def update_profile():
    conn = get_db()
    conn.execute("UPDATE profile SET name=?, title=?, bio=?, email=?, github=?, linkedin=?, theme=? WHERE id=1",
                 (request.form.get("name"), request.form.get("title"), request.form.get("bio"),
                  request.form.get("email"), request.form.get("github"), request.form.get("linkedin"),
                  request.form.get("theme")))
    conn.commit()
    conn.close()
    flash("Profile updated!")
    return redirect(url_for("admin"))


@app.route("/add_project", methods=["POST"])
def add_project():
    conn = get_db()
    conn.execute("INSERT INTO projects (name, description, tech, url, image, featured) VALUES (?,?,?,?,?,?)",
                 (request.form.get("name"), request.form.get("description"), request.form.get("tech"),
                  request.form.get("url"), request.form.get("image"), int(request.form.get("featured", 0))))
    conn.commit()
    conn.close()
    flash("Project added!")
    return redirect(url_for("admin"))


@app.route("/delete_project/<int:pid>")
def delete_project(pid):
    conn = get_db()
    conn.execute("DELETE FROM projects WHERE id=?", (pid,))
    conn.commit()
    conn.close()
    flash("Project deleted!")
    return redirect(url_for("admin"))


@app.route("/add_skill", methods=["POST"])
def add_skill():
    conn = get_db()
    conn.execute("INSERT INTO skills (name, level) VALUES (?,?)",
                 (request.form.get("name"), int(request.form.get("level", 50))))
    conn.commit()
    conn.close()
    flash("Skill added!")
    return redirect(url_for("admin"))


@app.route("/delete_skill/<int:sid>")
def delete_skill(sid):
    conn = get_db()
    conn.execute("DELETE FROM skills WHERE id=?", (sid,))
    conn.commit()
    conn.close()
    return redirect(url_for("admin"))


@app.route("/preview")
def preview():
    conn = get_db()
    profile = conn.execute("SELECT * FROM profile WHERE id=1").fetchone()
    projects = conn.execute("SELECT * FROM projects ORDER BY featured DESC, id").fetchall()
    skills = conn.execute("SELECT * FROM skills ORDER BY level DESC").fetchall()
    theme = THEMES.get(profile["theme"], THEMES["dark"])
    conn.close()
    return render_template("portfolio.html", profile=profile, projects=projects, skills=skills, theme=theme)


if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5009)
