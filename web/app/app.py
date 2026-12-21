"""AtlasLog — application métier de démonstration (groupe GRP04)."""
import os
import secrets
from pathlib import Path
import bcrypt
import psycopg
from flask import Flask, request, session, redirect, render_template_string, abort

app = Flask(__name__)
app.secret_key = os.environ["FLASK_SECRET_KEY"]
if len(app.secret_key) < 32 or app.secret_key.startswith("<VAULT:"):
    raise RuntimeError("Configurer une clé de session aléatoire de 32 caractères minimum")
app.config.update(MAX_CONTENT_LENGTH=8192, SESSION_COOKIE_SECURE=True, SESSION_COOKIE_HTTPONLY=True, SESSION_COOKIE_SAMESITE="Strict")

BCRYPT_COST = 12  # exigence CdC P3-S2 : coût >= 12


def database_password():
    directory = os.environ.get("CREDENTIALS_DIRECTORY")
    if directory is not None:
        if not directory or "DB_PASSWORD" in os.environ:
            raise RuntimeError("Configuration ambiguë des identifiants")
        password = (Path(directory) / "db_password").read_text(encoding="utf8").rstrip("\r\n")
    else:
        password = os.environ["DB_PASSWORD"]
    if not password or password.startswith("<VAULT:"):
        raise RuntimeError("Identifiant PostgreSQL absent")
    return password


def db():
    return psycopg.connect(
        host=os.environ["DB_HOST"], dbname=os.environ["DB_NAME"],
        user=os.environ["DB_USER"], password=database_password(),
        sslmode="verify-full", connect_timeout=5,
        sslrootcert=os.environ["DB_SSLROOTCERT"],
    )


def hash_password(plain: str) -> str:
    if len(plain) < 12 or len(plain.encode()) > 72:
        raise ValueError("Minimum 12 caractères, maximum 72 octets")
    return bcrypt.hashpw(plain.encode(), bcrypt.gensalt(rounds=BCRYPT_COST)).decode()


def check_password(plain: str, hashed: str) -> bool:
    try:
        return bcrypt.checkpw(plain.encode(), hashed.encode())
    except ValueError:
        return False


def mask(value: str, visible: int = 4) -> str:
    """Masquage (challenge P3-C1) : n'affiche que les derniers caractères."""
    if len(value) <= visible:
        return "•" * len(value)
    return "•" * max(len(value) - visible, 0) + value[-visible:]


@app.before_request
def protect_forms():
    if request.method == "POST":
        token = session.get("csrf")
        if not token or not secrets.compare_digest(token.encode(), request.form.get("csrf", "").encode()):
            abort(400)


@app.after_request
def no_cache(response):
    response.headers["Cache-Control"] = "no-store"
    return response


@app.errorhandler(psycopg.Error)
def unavailable(error):
    return "Service indisponible", 503


LOGIN = """<h1>AtlasLog (GRP04)</h1><form method=post>
<input name=username placeholder=Identifiant> <input name=password type=password placeholder="Mot de passe">
<button>Connexion</button><input type=hidden name=csrf value="{{ session.csrf }}"></form><p>{{ msg }}</p>"""

CLIENTS = """<h1>Clients</h1><p>Connecté : {{ user }} — <form method=post action=/logout><button>Déconnexion</button><input type=hidden name=csrf value="{{ session.csrf }}"></form></p>
<table border=1><tr><th>Nom</th><th>Email</th><th>Ville</th><th>Identifiant national</th><th>Carte</th></tr>
{% for c in rows %}<tr><td>{{c[0]}}</td><td>{{c[1]}}</td><td>{{c[2]}}</td><td>{{c[3]}}</td><td>{{c[4]}}</td></tr>{% endfor %}
</table>"""


@app.route("/", methods=["GET", "POST"])
def login():
    session.setdefault("csrf", secrets.token_urlsafe(32))
    msg = ""
    if request.method == "POST":
        with db() as conn:
            row = conn.execute("SELECT password_hash FROM app_user WHERE username = %s",
                               (request.form.get("username", ""),)).fetchone()
        if row and check_password(request.form.get("password", ""), row[0]):
            session.clear()
            session["csrf"] = secrets.token_urlsafe(32)
            session["user"] = request.form["username"]
            return redirect("/clients")
        msg = "Identifiants invalides"
    return render_template_string(LOGIN, msg=msg)


@app.get("/clients")
def clients():
    if "user" not in session:
        abort(401)
    masking = os.environ.get("MASKING", "on") != "off"
    with db() as conn:
        rows = conn.execute("SELECT full_name, email, city, national_id, card_number FROM customer ORDER BY id LIMIT 50").fetchall()
    if masking:
        rows = [(n, e, v, mask(nid), mask(card)) for (n, e, v, nid, card) in rows]
    return render_template_string(CLIENTS, rows=rows, user=session["user"])


@app.post("/logout")
def logout():
    session.clear()
    return redirect("/")
