
from flask import (
    Flask, render_template, request, redirect,
    url_for, session, flash, abort
)
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps
import sqlite3
import os

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "change-this-secret-key")

DATABASE = "placement.db"


# ---------------- DATABASE ----------------

def get_db():
    db = sqlite3.connect(DATABASE)
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA foreign_keys = ON")
    return db


def init_db():
    db = get_db()

    db.executescript("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        email TEXT UNIQUE NOT NULL,
        password TEXT NOT NULL,
        role TEXT NOT NULL,
        department TEXT DEFAULT '',
        skills TEXT DEFAULT '',
        cgpa REAL DEFAULT 0,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );

    CREATE TABLE IF NOT EXISTS jobs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        company_id INTEGER NOT NULL,
        title TEXT NOT NULL,
        description TEXT NOT NULL,
        skills TEXT NOT NULL,
        location TEXT NOT NULL,
        job_type TEXT NOT NULL,
        min_cgpa REAL DEFAULT 0,
        deadline TEXT NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY(company_id) REFERENCES users(id)
    );

    CREATE TABLE IF NOT EXISTS applications (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        job_id INTEGER NOT NULL,
        student_id INTEGER NOT NULL,
        resume_link TEXT NOT NULL,
        cover_note TEXT,
        status TEXT DEFAULT 'Applied',
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        UNIQUE(job_id, student_id),
        FOREIGN KEY(job_id) REFERENCES jobs(id),
        FOREIGN KEY(student_id) REFERENCES users(id)
    );
    """)

    # Create a default admin account
    admin = db.execute(
        "SELECT id FROM users WHERE email = ?",
        ("admin@portal.com",)
    ).fetchone()

    if not admin:
        db.execute("""
            INSERT INTO users (name, email, password, role)
            VALUES (?, ?, ?, ?)
        """, (
            "Administrator",
            "admin@portal.com",
            generate_password_hash("Admin@123"),
            "admin"
        ))

    db.commit()
    db.close()


# ---------------- AUTHENTICATION ----------------

def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if "user_id" not in session:
            flash("Please login first.", "error")
            return redirect(url_for("login"))
        return f(*args, **kwargs)
    return decorated


def role_required(*roles):
    def decorator(f):
        @wraps(f)
        def decorated(*args, **kwargs):
            if "user_id" not in session:
                return redirect(url_for("login"))

            if session.get("role") not in roles:
                abort(403)

            return f(*args, **kwargs)
        return decorated
    return decorator


# ---------------- HOME ----------------

@app.route("/")
def home():
    db = get_db()
    jobs = db.execute("""
        SELECT jobs.*, users.name AS company_name
        FROM jobs
        JOIN users ON jobs.company_id = users.id
        ORDER BY jobs.id DESC
        LIMIT 6
    """).fetchall()
    db.close()

    return render_template("jobs.html", jobs=jobs, home_page=True)


# ---------------- REGISTER ----------------

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        role = request.form.get("role", "")

        department = request.form.get("department", "").strip()
        skills = request.form.get("skills", "").strip()

        try:
            cgpa = float(request.form.get("cgpa", 0) or 0)
        except ValueError:
            flash("Enter a valid CGPA.", "error")
            return redirect(url_for("register"))

        if not name or not email or len(password) < 8:
            flash("Enter all details. Password must have at least 8 characters.", "error")
            return redirect(url_for("register"))

        if role not in ("student", "company"):
            flash("Invalid account type.", "error")
            return redirect(url_for("register"))

        if not (0 <= cgpa <= 10):
            flash("CGPA must be between 0 and 10.", "error")
            return redirect(url_for("register"))

        if role == "company":
            department = ""
            skills = ""
            cgpa = 0

        db = get_db()

        try:
            db.execute("""
                INSERT INTO users
                (name, email, password, role, department, skills, cgpa)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (
                name,
                email,
                generate_password_hash(password),
                role,
                department,
                skills,
                cgpa
            ))

            db.commit()
            flash("Registration successful. Please login.", "success")
            return redirect(url_for("login"))

        except sqlite3.IntegrityError:
            flash("Email already registered.", "error")

        finally:
            db.close()

    return render_template("register.html")


# ---------------- LOGIN ----------------

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        db = get_db()
        user = db.execute(
            "SELECT * FROM users WHERE email = ?",
            (email,)
        ).fetchone()
        db.close()

        if user and check_password_hash(user["password"], password):
            session.clear()
            session["user_id"] = user["id"]
            session["name"] = user["name"]
            session["role"] = user["role"]

            flash("Welcome, " + user["name"] + "!", "success")
            return redirect(url_for("dashboard"))

        flash("Invalid email or password.", "error")

    return render_template("login.html")


# ---------------- LOGOUT ----------------

@app.route("/logout")
def logout():
    session.clear()
    flash("You have logged out.", "success")
    return redirect(url_for("login"))


# ---------------- DASHBOARD ----------------

@app.route("/dashboard")
@login_required
def dashboard():
    db = get_db()
    role = session["role"]
    user_id = session["user_id"]

    if role == "student":
        user = db.execute(
            "SELECT * FROM users WHERE id = ?", (user_id,)
        ).fetchone()

        total = db.execute(
            "SELECT COUNT(*) FROM applications WHERE student_id = ?",
            (user_id,)
        ).fetchone()[0]

        selected = db.execute("""
            SELECT COUNT(*) FROM applications
            WHERE student_id = ? AND status = 'Selected'
        """, (user_id,)).fetchone()[0]

        applications = db.execute("""
            SELECT applications.*, jobs.title, users.name AS company_name
            FROM applications
            JOIN jobs ON applications.job_id = jobs.id
            JOIN users ON jobs.company_id = users.id
            WHERE applications.student_id = ?
            ORDER BY applications.id DESC
        """, (user_id,)).fetchall()

        db.close()

        return render_template(
            "dashboard.html",
            role=role,
            user=user,
            total=total,
            selected=selected,
            applications=applications
        )

    elif role == "company":
        total_jobs = db.execute(
            "SELECT COUNT(*) FROM jobs WHERE company_id = ?",
            (user_id,)
        ).fetchone()[0]

        applicants = db.execute("""
            SELECT COUNT(*)
            FROM applications
            JOIN jobs ON applications.job_id = jobs.id
            WHERE jobs.company_id = ?
        """, (user_id,)).fetchone()[0]

        db.close()

        return render_template(
            "dashboard.html",
            role=role,
            total_jobs=total_jobs,
            applicants=applicants
        )

    else:
        students = db.execute(
            "SELECT COUNT(*) FROM users WHERE role = 'student'"
        ).fetchone()[0]

        companies = db.execute(
            "SELECT COUNT(*) FROM users WHERE role = 'company'"
        ).fetchone()[0]

        total_jobs = db.execute(
            "SELECT COUNT(*) FROM jobs"
        ).fetchone()[0]

        total_applications = db.execute(
            "SELECT COUNT(*) FROM applications"
        ).fetchone()[0]

        db.close()

        return render_template(
            "dashboard.html",
            role=role,
            students=students,
            companies=companies,
            total_jobs=total_jobs,
            total_applications=total_applications
        )


# ---------------- JOB LISTING & SEARCH ----------------

@app.route("/jobs")
def jobs():
    search = request.args.get("search", "").strip()
    location = request.args.get("location", "").strip()

    db = get_db()

    query = """
        SELECT jobs.*, users.name AS company_name
        FROM jobs
        JOIN users ON jobs.company_id = users.id
        WHERE 1=1
    """
    params = []

    if search:
        query += " AND (jobs.title LIKE ? OR jobs.skills LIKE ? OR users.name LIKE ?)"
        params.extend([f"%{search}%"] * 3)

    if location:
        query += " AND jobs.location LIKE ?"
        params.append(f"%{location}%")

    query += " ORDER BY jobs.id DESC"

    job_list = db.execute(query, params).fetchall()
    db.close()

    return render_template(
        "jobs.html",
        jobs=job_list,
        home_page=False
    )


# ---------------- POST JOB ----------------

@app.route("/post-job", methods=["GET", "POST"])
@role_required("company")
def post_job():
    if request.method == "POST":
        title = request.form.get("title", "").strip()
        description = request.form.get("description", "").strip()
        skills = request.form.get("skills", "").strip()
        location = request.form.get("location", "").strip()
        job_type = request.form.get("job_type", "")
        deadline = request.form.get("deadline", "")

        try:
            min_cgpa = float(request.form.get("min_cgpa", 0))
        except ValueError:
            flash("Enter a valid minimum CGPA.", "error")
            return redirect(url_for("post_job"))

        if not all([title, description, skills, location, job_type, deadline]):
            flash("Please fill all fields.", "error")
            return redirect(url_for("post_job"))

        if job_type not in ("Full-time", "Internship", "Part-time"):
            flash("Invalid job type.", "error")
            return redirect(url_for("post_job"))

        if not 0 <= min_cgpa <= 10:
            flash("Minimum CGPA must be between 0 and 10.", "error")
            return redirect(url_for("post_job"))

        db = get_db()
        db.execute("""
            INSERT INTO jobs
            (company_id, title, description, skills, location,
             job_type, min_cgpa, deadline)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            session["user_id"],
            title,
            description,
            skills,
            location,
            job_type,
            min_cgpa,
            deadline
        ))

        db.commit()
        db.close()

        flash("Job posted successfully.", "success")
        return redirect(url_for("dashboard"))

    return render_template("post_job.html")


# ---------------- APPLY FOR JOB ----------------

@app.route("/apply/<int:job_id>", methods=["POST"])
@role_required("student")
def apply(job_id):
    resume_link = request.form.get("resume_link", "").strip()
    cover_note = request.form.get("cover_note", "").strip()

    if not resume_link.startswith(("https://", "http://")):
        flash("Please provide a valid resume URL.", "error")
        return redirect(url_for("jobs"))

    db = get_db()

    job = db.execute(
        "SELECT * FROM jobs WHERE id = ?", (job_id,)
    ).fetchone()

    student = db.execute(
        "SELECT * FROM users WHERE id = ?",
        (session["user_id"],)
    ).fetchone()

    if not job:
        db.close()
        abort(404)

    from datetime import date

    if job["deadline"] < date.today().isoformat():
        db.close()
        flash("Application deadline has passed.", "error")
        return redirect(url_for("jobs"))

    if student["cgpa"] < job["min_cgpa"]:
        db.close()
        flash("You do not meet the minimum CGPA requirement.", "error")
        return redirect(url_for("jobs"))

    try:
        db.execute("""
            INSERT INTO applications
            (job_id, student_id, resume_link, cover_note)
            VALUES (?, ?, ?, ?)
        """, (
            job_id,
            session["user_id"],
            resume_link,
            cover_note
        ))

        db.commit()
        flash("Application submitted successfully.", "success")

    except sqlite3.IntegrityError:
        flash("You have already applied for this job.", "error")

    finally:
        db.close()

    return redirect(url_for("jobs"))


# ---------------- COMPANY APPLICATIONS ----------------

@app.route("/applications")
@role_required("company", "admin")
def applications():
    db = get_db()

    if session["role"] == "company":
        records = db.execute("""
            SELECT applications.*, jobs.title,
                   users.name AS student_name,
                   users.email, users.department, users.cgpa
            FROM applications
            JOIN jobs ON applications.job_id = jobs.id
            JOIN users ON applications.student_id = users.id
            WHERE jobs.company_id = ?
            ORDER BY applications.id DESC
        """, (session["user_id"],)).fetchall()
    else:
        records = db.execute("""
            SELECT applications.*, jobs.title,
                   users.name AS student_name,
                   users.email, users.department, users.cgpa
            FROM applications
            JOIN jobs ON applications.job_id = jobs.id
            JOIN users ON applications.student_id = users.id
            ORDER BY applications.id DESC
        """).fetchall()

    db.close()

    return render_template("applications.html", records=records)


# ---------------- UPDATE APPLICATION STATUS ----------------

@app.route("/update-status/<int:application_id>", methods=["POST"])
@role_required("company", "admin")
def update_status(application_id):
    status = request.form.get("status")

    if status not in ("Applied", "Shortlisted", "Interview", "Selected", "Rejected"):
        abort(400)

    db = get_db()

    application = db.execute("""
        SELECT applications.id, jobs.company_id
        FROM applications
        JOIN jobs ON applications.job_id = jobs.id
        WHERE applications.id = ?
    """, (application_id,)).fetchone()

    if not application:
        db.close()
        abort(404)

    if (
        session["role"] == "company"
        and application["company_id"] != session["user_id"]
    ):
        db.close()
        abort(403)

    db.execute(
        "UPDATE applications SET status = ? WHERE id = ?",
        (status, application_id)
    )

    db.commit()
    db.close()

    flash("Application status updated.", "success")
    return redirect(url_for("applications"))


# ---------------- ERROR HANDLERS ----------------

@app.errorhandler(403)
def forbidden(error):
    return "403 - You are not authorized to access this page.", 403


@app.errorhandler(404)
def not_found(error):
    return "404 - Page or record not found.", 404


# ---------------- START APPLICATION ----------------

if __name__ == "__main__":
    init_db()
    app.run(debug=True)
