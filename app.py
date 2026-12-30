from datetime import datetime
from functools import wraps

from flask import Flask, render_template, request, redirect, url_for, session, flash
from werkzeug.security import check_password_hash, generate_password_hash

from database import get_db_connection, create_tables, insert_demo_users

app = Flask(__name__)
app.secret_key = "change-this-demo-secret-key-before-deployment"

STATUSER = ["Åpen", "Under behandling", "Løst"]
VANSKELIGHETSGRADER = ["Enkel", "Middels", "Vanskelig", "Svært vanskelig"]
PRIORITETER = ["Lav", "Middels", "Høy", "Kritisk"]


def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if "username" not in session:
            return redirect(url_for("login"))
        return view(*args, **kwargs)
    return wrapped


def roles_required(*roles):
    def decorator(view):
        @wraps(view)
        def wrapped(*args, **kwargs):
            if "username" not in session:
                return redirect(url_for("login"))
            if session.get("role") not in roles:
                flash("Du har ikke tilgang til denne funksjonen.", "error")
                return redirect(url_for("dashboard"))
            return view(*args, **kwargs)
        return wrapped
    return decorator


def get_all_problems():
    """Return database rows with the field names expected by dashboard.html."""
    conn = get_db_connection()
    rows = conn.execute("""
        SELECT
            id,
            title AS tittel,
            description AS beskrivelse,
            category AS kategori,
            registered_by AS registrert_av,
            created_at AS opprettet,
            status,
            assigned_to AS tildelt_til,
            difficulty AS vanskelighetsgrad,
            priority AS prioritet
        FROM problems
        ORDER BY id DESC
    """).fetchall()
    conn.close()
    return [dict(row) for row in rows]


def find_problem(problem_id):
    conn = get_db_connection()
    row = conn.execute("""
        SELECT
            id,
            title AS tittel,
            description AS beskrivelse,
            category AS kategori,
            registered_by AS registrert_av,
            created_at AS opprettet,
            status,
            assigned_to AS tildelt_til,
            difficulty AS vanskelighetsgrad,
            priority AS prioritet
        FROM problems
        WHERE id = ?
    """, (problem_id,)).fetchone()
    conn.close()
    return dict(row) if row else None


def active_assignments(employee):
    conn = get_db_connection()
    row = conn.execute("""
        SELECT COUNT(*) AS total
        FROM problems
        WHERE assigned_to = ?
          AND status IN ('Åpen', 'Under behandling')
    """, (employee,)).fetchone()
    conn.close()
    return row["total"]


def sorted_it_staff():
    conn = get_db_connection()
    rows = conn.execute("""
        SELECT u.username
        FROM users AS u
        WHERE u.role = 'it_medarbeider'
        ORDER BY (
            SELECT COUNT(*)
            FROM problems AS p
            WHERE p.assigned_to = u.username
              AND p.status IN ('Åpen', 'Under behandling')
        ), u.username
    """).fetchall()
    conn.close()
    return [row["username"] for row in rows]


def password_matches(stored_password, entered_password):
    """Accept old demo passwords and upgrade them to hashes at first login."""
    if stored_password.startswith(("scrypt:", "pbkdf2:")):
        return check_password_hash(stored_password, entered_password)
    return stored_password == entered_password


@app.route("/", methods=["GET", "POST"])
def login():
    """Handle user login and role selection. If the user is already logged in, redirect to the dashboard."""
    if "username" in session:
        return redirect(url_for("dashboard"))
    if request.method == "POST":
        role_choice = request.form.get("role", "")
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        conn = get_db_connection()
        user = conn.execute("""
            SELECT id, username, password, role
            FROM users
            WHERE username = ?
        """, (username,)).fetchone()

        if user and user["role"] == role_choice and password_matches(user["password"], password):
            # Convert a legacy plaintext demo password into a password hash.
            if not user["password"].startswith(("scrypt:", "pbkdf2:")):
                conn.execute(
                    "UPDATE users SET password = ? WHERE id = ?",
                    (generate_password_hash(password), user["id"])
                )
                conn.commit()

            conn.close()
            session.clear()
            session["username"] = username
            session["role"] = role_choice
            return redirect(url_for("dashboard"))

        conn.close()
        flash("Feil rolle, brukernavn eller passord.", "error")

    return render_template("login.html")


@app.route("/dashboard")
@login_required
def dashboard():
    role = session["role"]
    username = session["username"]
    problems = get_all_problems()

    if role == "it_medarbeider":
        mine_problemer = [
            problem for problem in problems
            if problem["tildelt_til"] == username
            and problem["status"] in ("Åpen", "Under behandling")
        ]
    else:
        mine_problemer = []

    staff = sorted_it_staff()

    return render_template(
        "dashboard.html",
        role=role,
        username=username,
        problems=problems,
        mine_problemer=mine_problemer,
        staff=staff,
        active_assignments=active_assignments,
        statuses=STATUSER,
        difficulties=VANSKELIGHETSGRADER,
        priorities=PRIORITETER
    )


@app.route("/problems/add", methods=["POST"])
@roles_required("ansatt")
def add_problem():
    title = request.form.get("title", "").strip()
    description = request.form.get("description", "").strip()

    if not title or not description:
        flash("Både tittel og beskrivelse må fylles ut.", "error")
        return redirect(url_for("dashboard"))

    conn = get_db_connection()
    cursor = conn.execute("""
        INSERT INTO problems
            (title, description, category, registered_by, created_at,
             status, assigned_to, difficulty, priority)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        title,
        description,
        "IT-support",
        session["username"],
        datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "Åpen",
        None,
        None,
        None
    ))
    problem_id = cursor.lastrowid
    conn.commit()
    conn.close()

    flash(f"IT-problem #{problem_id} er registrert.", "success")
    return redirect(url_for("dashboard"))


@app.route("/problems/<int:problem_id>/status", methods=["POST"])
@roles_required("ansatt", "it_medarbeider", "administrator")
def update_status(problem_id):
    new_status = request.form.get("status")

    if new_status not in STATUSER:
        flash("Ugyldig status.", "error")
        return redirect(url_for("dashboard"))

    conn = get_db_connection()

    problem = conn.execute(
        "SELECT id FROM problems WHERE id = ?",
        (problem_id,)
    ).fetchone()

    if not problem:
        flash("Fant ikke saken.", "error")
    else:
        conn.execute(
            "UPDATE problems SET status = ? WHERE id = ?",
            (new_status, problem_id)
        )
        conn.commit()
        flash(
            f"Status for sak #{problem_id} er endret til {new_status}.",
            "success"
        )

    conn.close()
    return redirect(url_for("dashboard"))


@app.route("/problems/<int:problem_id>/assign", methods=["POST"])
@roles_required("administrator")
def assign_problem(problem_id):
    problem = find_problem(problem_id)
    employee = request.form.get("employee")
    staff = sorted_it_staff()

    if not problem:
        flash("Fant ikke saken.", "error")
    elif problem["status"] == "Løst":
        flash("En løst sak kan ikke tildeles.", "error")
    elif employee not in staff:
        flash("Velg en gyldig IT-medarbeider.", "error")
    else:
        conn = get_db_connection()
        conn.execute(
            "UPDATE problems SET assigned_to = ? WHERE id = ?",
            (employee, problem_id)
        )
        conn.commit()
        conn.close()
        flash(f"Sak #{problem_id} er tildelt {employee}.", "success")

    return redirect(url_for("dashboard"))


@app.route("/problems/<int:problem_id>/assess", methods=["POST"])
@roles_required("administrator")
def assess_problem(problem_id):
    problem = find_problem(problem_id)
    difficulty = request.form.get("difficulty")
    priority = request.form.get("priority")

    if not problem:
        flash("Fant ikke saken.", "error")
    elif difficulty not in VANSKELIGHETSGRADER or priority not in PRIORITETER:
        flash("Velg gyldig vanskelighetsgrad og prioritet.", "error")
    else:
        conn = get_db_connection()
        conn.execute("""
            UPDATE problems
            SET difficulty = ?, priority = ?
            WHERE id = ?
        """, (difficulty, priority, problem_id))
        conn.commit()
        conn.close()
        flash(f"Sak #{problem_id} er vurdert.", "success")

    return redirect(url_for("dashboard"))


@app.route("/problems/<int:problem_id>/delete", methods=["POST"])
@roles_required("administrator")
def delete_problem(problem_id):
    problem = find_problem(problem_id)

    if problem:
        conn = get_db_connection()
        conn.execute("DELETE FROM problems WHERE id = ?", (problem_id,))
        conn.commit()
        conn.close()
        flash(f"Sak #{problem_id} er slettet.", "success")
    else:
        flash("Fant ikke saken.", "error")

    return redirect(url_for("dashboard"))


@app.route("/logout")
def logout():
    session.clear()
    flash("Du er logget ut.", "success")
    return redirect(url_for("login"))


if __name__ == "__main__":
    # Ensure that the database tables and demo accounts exist.
    create_tables()
    insert_demo_users()
    app.run(debug=True)
