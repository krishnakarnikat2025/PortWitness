import os
import csv
import io
import mysql.connector

from flask import (
    Flask, request, redirect, url_for, session,
    render_template_string, flash, Response
)
from werkzeug.security import generate_password_hash, check_password_hash


# =====================================================
# 1. DATABASE CONFIGURATION
# =====================================================

DB = {
    "host": "localhost",
    "user": "root",
    "password": os.getenv("DB_PASSWORD", "Karnika@1967"),
    "database": "usb_guard"
}

app = Flask(__name__)
app.secret_key = os.getenv(
    "FLASK_SECRET_KEY",
    "portwitness-local-development-key"
)


def get_connection():
    return mysql.connector.connect(**DB)


def q(sql, args=(), fetch=True):
    conn = get_connection()
    cur = conn.cursor()

    try:
        cur.execute(sql, args)
        rows = cur.fetchall() if fetch else None
        conn.commit()
        return rows
    finally:
        cur.close()
        conn.close()


# =====================================================
# 2. ADMIN ACCOUNT TABLE
# =====================================================

def initialize_database():
    q("""
        CREATE TABLE IF NOT EXISTS admin_users (
            id INT AUTO_INCREMENT PRIMARY KEY,
            username VARCHAR(100) NOT NULL UNIQUE,
            email VARCHAR(150) NOT NULL UNIQUE,
            password_hash VARCHAR(255) NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """, fetch=False)


# =====================================================
# 3. SHARED LOGIN / REGISTER DESIGN
# =====================================================

AUTH_STYLE = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

* { box-sizing: border-box; }

body {
    margin: 0;
    font-family: Inter, sans-serif;
    background: #1C0B2E;
    color: white;
}

.auth-container {
    min-height: 100vh;
    display: grid;
    grid-template-columns: 1fr 1fr;
}

.brand-panel {
    position: relative;
    overflow: hidden;
    background: linear-gradient(145deg,#F4E9FC,#E9D6F8);
    color: #351052;
    display: flex;
    flex-direction: column;
    justify-content: center;
    padding: 10%;
}

.brand-content {
    position: relative;
    z-index: 2;
}

.brand-content h1 {
    font-size: clamp(38px,5vw,65px);
    font-weight: 800;
    letter-spacing: -3px;
    margin: 0 0 20px;
}

.brand-content h1 span { color: #843BC5; }

.brand-content .tagline {
    font-size: 18px;
    line-height: 1.9;
    color: #67447F;
    font-weight: 500;
}

.brand-icon {
    font-size: 55px;
    color: #843BC5;
    margin-bottom: 15px;
}

.waves {
    position: absolute;
    bottom: 0;
    left: 0;
    width: 100%;
}

.form-panel {
    display: flex;
    align-items: center;
    justify-content: center;
    padding: 40px;
    background:
        radial-gradient(ellipse at 80% 10%,#51206C,transparent 55%),
        linear-gradient(145deg,#29113F,#170923);
}

.form-box {
    width: 100%;
    max-width: 410px;
}

.form-box .eyebrow {
    color: #C79CEB;
    font-size: 12px;
    font-weight: 700;
    letter-spacing: 3px;
    margin-bottom: 15px;
}

.form-box h2 {
    font-size: 36px;
    margin: 0 0 12px;
    font-weight: 800;
}

.form-box .subtitle {
    color: #CBB8DA;
    font-size: 14px;
    margin-bottom: 35px;
    line-height: 1.6;
}

.form-box label {
    display: block;
    color: #E8DCF1;
    font-size: 13px;
    margin: 20px 0 9px;
    font-weight: 600;
}

.form-box input {
    width: 100%;
    padding: 15px;
    border-radius: 10px;
    background: #321A45;
    border: 1px solid #684280;
    color: white;
    outline: none;
    font-size: 14px;
}

.form-box input:focus {
    border-color: #C08AE9;
    box-shadow: 0 0 0 3px #A65BDB25;
}

.form-box input::placeholder { color: #A995B9; }

.primary-btn {
    width: 100%;
    padding: 15px;
    border: none;
    border-radius: 10px;
    background: linear-gradient(100deg,#A15ADB,#7634B1);
    color: white;
    font-size: 15px;
    font-weight: 700;
    margin-top: 28px;
    cursor: pointer;
}

.primary-btn:hover { filter: brightness(1.12); }

.switch-link {
    color: #C9B4DE;
    text-align: center;
    font-size: 13px;
    margin-top: 25px;
}

.switch-link a {
    color: #D5A8FA;
    font-weight: 700;
    text-decoration: none;
}

.error {
    background: #51223E;
    color: #FFB5CC;
    padding: 12px;
    border-radius: 8px;
    margin-bottom: 15px;
    font-size: 13px;
}

@media(max-width:750px) {
    .auth-container { grid-template-columns: 1fr; }
    .brand-panel { min-height: 300px; padding: 40px; }
    .brand-content h1 { font-size: 42px; }
    .form-panel { padding: 45px 25px; }
}
</style>
"""


# =====================================================
# 4. LOGIN PAGE
# =====================================================

LOGIN = """
<!DOCTYPE html>
<html>
<head>
<title>PortWitness | Login</title>
<meta name="viewport" content="width=device-width, initial-scale=1">
""" + AUTH_STYLE + """
</head>
<body>

<div class="auth-container">

    <section class="brand-panel">
        <div class="brand-content">
            <div class="brand-icon">⬡</div>
            <h1>Port<span>Witness</span></h1>
            <div class="tagline">
                Secure Access.<br>
                Smarter Control.
            </div>
        </div>

        <svg class="waves" viewBox="0 0 700 200"
             preserveAspectRatio="none">
            <path d="M0 100 Q175 20 350 100 T700 80 V200 H0Z"
                  fill="#D6B7F0" opacity=".6"/>
            <path d="M0 130 Q175 50 350 130 T700 110"
                  fill="none" stroke="#B987E5" stroke-width="3"/>
            <path d="M0 160 Q175 80 350 160 T700 140 V200 H0Z"
                  fill="#C99DEB" opacity=".5"/>
        </svg>
    </section>

    <section class="form-panel">
        <div class="form-box">

            <div class="eyebrow">ADMIN PORTAL</div>
            <h2>Welcome Back</h2>
            <p class="subtitle">
                Sign in to access your PortWitness dashboard
                and manage USB device security.
            </p>

            {% if err %}
                <div class="error">{{ err }}</div>
            {% endif %}

            <form method="POST">

                <label>Username</label>
                <input type="text" name="username"
                       placeholder="Enter your username"
                       required autofocus>

                <label>Password</label>
                <input type="password" name="password"
                       placeholder="Enter your password"
                       required>

                <button class="primary-btn" type="submit">
                    Sign In →
                </button>

            </form>

            <div class="switch-link">
                Don't have an account?
                <a href="{{ url_for('register') }}">Create Account</a>
            </div>

        </div>
    </section>

</div>
</body>
</html>
"""


# =====================================================
# 5. REGISTRATION PAGE
# =====================================================

REGISTER = """
<!DOCTYPE html>
<html>
<head>
<title>PortWitness | Create Account</title>
<meta name="viewport" content="width=device-width, initial-scale=1">
""" + AUTH_STYLE + """
</head>
<body>

<div class="auth-container">

    <section class="brand-panel">
        <div class="brand-content">
            <div class="brand-icon">⬡</div>
            <h1>Port<span>Witness</span></h1>
            <div class="tagline">
                Secure Access.<br>
                Smarter Control.
            </div>
        </div>

        <svg class="waves" viewBox="0 0 700 200"
             preserveAspectRatio="none">
            <path d="M0 100 Q175 20 350 100 T700 80 V200 H0Z"
                  fill="#D6B7F0" opacity=".6"/>
            <path d="M0 130 Q175 50 350 130 T700 110"
                  fill="none" stroke="#B987E5" stroke-width="3"/>
            <path d="M0 160 Q175 80 350 160 T700 140 V200 H0Z"
                  fill="#C99DEB" opacity=".5"/>
        </svg>
    </section>

    <section class="form-panel">
        <div class="form-box">

            <div class="eyebrow">ADMIN REGISTRATION</div>
            <h2>Create Account</h2>
            <p class="subtitle">
                Create your administrator account to get started.
            </p>

            {% if err %}
                <div class="error">{{ err }}</div>
            {% endif %}

            <form method="POST">

                <label>Username</label>
                <input type="text" name="username"
                       placeholder="Choose a username"
                       minlength="3" maxlength="100"
                       required>

                <label>Email Address</label>
                <input type="email" name="email"
                       placeholder="Enter your email"
                       maxlength="150" required>

                <label>Password</label>
                <input type="password" name="password"
                       placeholder="Create a password"
                       minlength="8" required>

                <label>Confirm Password</label>
                <input type="password" name="confirm_password"
                       placeholder="Re-enter your password"
                       minlength="8" required>

                <button class="primary-btn" type="submit">
                    Create Account →
                </button>

            </form>

            <div class="switch-link">
                Already have an account?
                <a href="{{ url_for('login') }}">Sign In</a>
            </div>

        </div>
    </section>

</div>
</body>
</html>
"""


# =====================================================
# 6. LOGIN ROUTE
# =====================================================

@app.route("/login", methods=["GET", "POST"])
def login():

    if session.get("ok"):
        return redirect(url_for("home"))

    err = ""

    if request.method == "POST":

        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        users = q(
            "SELECT id, username, password_hash "
            "FROM admin_users WHERE username = %s",
            (username,)
        )

        if users and check_password_hash(
            users[0][2], password
        ):
            session.clear()
            session["ok"] = True
            session["username"] = users[0][1]

            return redirect(url_for("home"))

        err = "Invalid username or password."

    return render_template_string(LOGIN, err=err)


# =====================================================
# 7. REGISTRATION ROUTE
# =====================================================

@app.route("/register", methods=["GET", "POST"])
def register():

    if session.get("ok"):
        return redirect(url_for("home"))

    err = ""

    if request.method == "POST":

        username = request.form.get("username", "").strip()
        email = request.form.get("email", "").strip()
        password = request.form.get("password", "")
        confirm = request.form.get("confirm_password", "")

        if len(username) < 3:
            err = "Username must contain at least 3 characters."

        elif len(username) > 100 or len(email) > 150:
            err = "Username or email is too long."

        elif password != confirm:
            err = "Passwords do not match."

        elif len(password) < 8:
            err = "Password must contain at least 8 characters."

        else:
            existing = q(
                "SELECT id FROM admin_users "
                "WHERE username = %s OR email = %s",
                (username, email)
            )

            if existing:
                err = "Username or email already exists."

            else:
                password_hash = generate_password_hash(password)

                q(
                    """
                    INSERT INTO admin_users
                    (username, email, password_hash)
                    VALUES (%s, %s, %s)
                    """,
                    (username, email, password_hash),
                    fetch=False
                )

                flash("Account created successfully. Please sign in.")
                return redirect(url_for("login"))

    return render_template_string(REGISTER, err=err)


# =====================================================
# 8. DASHBOARD DESIGN
# =====================================================

PAGE = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

* { box-sizing: border-box; }

body {
    margin: 0;
    font-family: Inter, sans-serif;
    background: #180B28;
    color: white;
}

.layout {
    display: grid;
    grid-template-columns: 260px minmax(0,1fr);
    min-height: 100vh;
}

.sidebar {
    background: linear-gradient(145deg,#F4E9FC,#E9D6F8);
    color: #351052;
    position: relative;
    overflow: hidden;
    padding: 30px 20px;
    display: flex;
    flex-direction: column;
}

.brand {
    text-align: center;
    border-bottom: 1px solid #C7A5E2;
    padding-bottom: 25px;
}

.brand .logo {
    font-size: 45px;
    color: #843BC5;
}

.brand h1 {
    font-size: 27px;
    letter-spacing: -1px;
    margin: 8px 0;
}

.brand h1 span { color: #843BC5; }

.brand p {
    font-size: 11px;
    letter-spacing: 3px;
    font-weight: 700;
}

nav { margin-top: 30px; z-index: 2; }

nav a {
    display: flex;
    align-items: center;
    gap: 14px;
    padding: 15px;
    margin-bottom: 9px;
    border-radius: 12px;
    color: #351052;
    font-weight: 600;
    font-size: 14px;
    text-decoration: none;
}

nav a:hover, nav a.active {
    background: linear-gradient(100deg,#873FC8,#48176E);
    color: white;
}

.nav-spacer { flex: 1; }

.logout {
    border-top: 1px solid #C7A5E2;
    padding-top: 15px;
    z-index: 2;
}

.logout a {
    color: #351052;
    text-decoration: none;
    font-weight: 600;
    padding: 12px;
    display: block;
}

.waves {
    position: absolute;
    width: 100%;
    bottom: 0;
    left: 0;
    pointer-events: none;
}

.main {
    min-width: 0;
    padding: 35px;
    background:
        radial-gradient(ellipse at 80% 0%,#50206B,transparent 42%),
        linear-gradient(145deg,#29113F,#180B28);
}

.topbar {
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 15px;
    margin-bottom: 35px;
}

.topbar h2 {
    font-size: clamp(23px,3vw,33px);
    margin: 0 0 8px;
}

.topbar p { color: #CBB8DA; margin: 0; }

.admin {
    display: flex;
    align-items: center;
    gap: 12px;
    font-weight: 600;
}

.avatar {
    width: 44px;
    height: 44px;
    display: grid;
    place-items: center;
    border-radius: 50%;
    background: linear-gradient(135deg,#C18AFF,#7929CA);
    font-size: 19px;
}

.stats {
    display: grid;
    grid-template-columns: repeat(4,minmax(0,1fr));
    gap: 16px;
    margin-bottom: 30px;
}

.stat {
    background: linear-gradient(145deg,#351A48,#24102F);
    border: 1px solid #70418E;
    border-radius: 17px;
    padding: 22px;
    min-width: 0;
}

.stat .icon { font-size: 27px; }
.stat .label { color: #DCC9EA; font-size: 13px; margin-top: 12px; }
.stat .number { font-size: 34px; font-weight: 800; margin-top: 5px; }

.content {
    display: grid;
    grid-template-columns: minmax(0,1fr) 285px;
    gap: 20px;
    align-items: start;
}

.panel {
    background: linear-gradient(145deg,#321743,#21102F);
    border: 1px solid #70418E;
    border-radius: 18px;
    padding: 22px;
    min-width: 0;
}

.panel h3 { margin: 0; font-size: 19px; }

.panel-title {
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 10px;
    margin-bottom: 22px;
}

.panel-title a {
    color: #D5A8FA;
    text-decoration: none;
    font-size: 12px;
}

.table-wrap { overflow-x: auto; }

table {
    width: 100%;
    min-width: 620px;
    border-collapse: collapse;
    font-size: 12px;
}

th {
    background: #48235F;
    color: #E8D8F5;
    text-align: left;
    padding: 14px 10px;
}

td {
    padding: 15px 10px;
    border-bottom: 1px solid #492858;
    color: #EADFF1;
}

.status {
    display: inline-block;
    border-radius: 25px;
    padding: 7px 10px;
    font-size: 10px;
    font-weight: 700;
    white-space: nowrap;
}

.ALLOWED { color:#76E99A; background:#153E2C; }
.REJECTED { color:#FF8BAA; background:#4B1933; }
.PENDING { color:#FFD48B; background:#4A321A; }

button {
    background: #68329A;
    color: white;
    border: 1px solid #B36BEB;
    border-radius: 7px;
    padding: 8px 12px;
    cursor: pointer;
    font-weight: 600;
}

button:hover { background: #843FC8; }

.right {
    display: flex;
    flex-direction: column;
    gap: 20px;
}

.system {
    text-align: center;
    padding: 25px 10px;
}

.system .shield { font-size: 55px; }

.online {
    display: inline-block;
    background: #17432C;
    border: 1px solid #36B76D;
    color: #8DF0AE;
    padding: 9px 16px;
    border-radius: 25px;
    font-size: 12px;
    margin-top: 15px;
}

.quick {
    display: flex;
    flex-direction: column;
    gap: 12px;
}

.quick a {
    background: #45225F;
    border: 1px solid #70418E;
    color: white;
    border-radius: 10px;
    padding: 14px;
    text-decoration: none;
    font-size: 13px;
}

.quick a:hover { background: #68329A; }

.whitelist { margin-top: 22px; }

.device {
    display: flex;
    justify-content: space-between;
    gap: 12px;
    padding: 13px 0;
    border-bottom: 1px solid #492858;
    font-size: 13px;
}

.device small { color: #CBB8DA; }

.empty {
    padding: 25px;
    text-align: center;
    color: #CBB8DA;
}

.notice {
    background: #48235F;
    padding: 12px;
    border-radius: 9px;
    margin-bottom: 15px;
    color: #EBDCF8;
    font-size: 13px;
}

@media(max-width:1100px) {
    .content { grid-template-columns: 1fr; }
    .right { display: grid; grid-template-columns: 1fr 1fr; }
}

@media(max-width:800px) {
    .layout { grid-template-columns: 1fr; }
    .sidebar { min-height: auto; }
    nav { display: flex; overflow-x: auto; margin-top: 15px; }
    nav a { white-space: nowrap; }
    .waves { display: none; }
    .stats { grid-template-columns: repeat(2,minmax(0,1fr)); }
    .main { padding: 22px; }
}

@media(max-width:500px) {
    .right { grid-template-columns: 1fr; }
    .topbar { align-items: flex-start; }
    .admin { font-size: 11px; }
    .stat { padding: 13px; }
    .stat .number { font-size: 27px; }
}
</style>

<div class="layout">

    <aside class="sidebar">

        <div class="brand">
            <div class="logo">⬡</div>
            <h1>Port<span>Witness</span></h1>
            <p>ADMIN PORTAL</p>
        </div>

        <nav>
            <a href="/" class="active">⌂ &nbsp; Dashboard</a>
            <a href="#activity">▤ &nbsp; Device Logs</a>
            <a href="#whitelist">♢ &nbsp; Whitelist</a>
            <a href="#activity">♧ &nbsp; Access Requests</a>
            <a href="{{ url_for('download_report') }}">▥ &nbsp; Reports</a>
        </nav>

        <div class="nav-spacer"></div>

        <div class="logout">
            <a href="{{ url_for('logout') }}">⇥ &nbsp; Logout</a>
        </div>

        <svg class="waves" viewBox="0 0 300 170"
             preserveAspectRatio="none">
            <path d="M0 100 Q75 35 150 105 T300 80 V170 H0Z"
                  fill="#D6B7F0" opacity=".6"/>
            <path d="M0 125 Q80 65 155 120 T300 105"
                  fill="none" stroke="#B987E5" stroke-width="2"/>
            <path d="M0 145 Q80 90 155 145 T300 130 V170 H0Z"
                  fill="#C99DEB" opacity=".45"/>
        </svg>

    </aside>


    <main class="main">

        <header class="topbar">
            <div>
                <h2>Welcome back, {{ username }}! 👋</h2>
                <p>Monitor and manage USB device access</p>
            </div>

            <div class="admin">
                <div class="avatar">{{ username[:1]|upper }}</div>
                {{ username }}
            </div>
        </header>


        <section class="stats">

            <div class="stat">
                <div class="icon">♧</div>
                <div class="label">Total Devices</div>
                <div class="number">{{ total_devices }}</div>
            </div>

            <div class="stat">
                <div class="icon" style="color:#76E99A">✓</div>
                <div class="label">Approved</div>
                <div class="number">{{ approved }}</div>
            </div>

            <div class="stat">
                <div class="icon" style="color:#FF8BAA">✕</div>
                <div class="label">Rejected</div>
                <div class="number">{{ rejected }}</div>
            </div>

            <div class="stat">
                <div class="icon" style="color:#FFD48B">◷</div>
                <div class="label">Pending</div>
                <div class="number">{{ pending }}</div>
            </div>

        </section>


        <section class="content">

            <div class="panel" id="activity">

                <div class="panel-title">
                    <h3>▤ &nbsp; Recent USB Activity</h3>
                    <a href="{{ url_for('download_report') }}">
                        Download Report ↓
                    </a>
                </div>

                {% with messages = get_flashed_messages() %}
                    {% for message in messages %}
                        <div class="notice">{{ message }}</div>
                    {% endfor %}
                {% endwith %}

                <div class="table-wrap">
                    <table>
                        <thead>
                            <tr>
                                <th>Time</th>
                                <th>Serial Number</th>
                                <th>Status</th>
                                <th>Reason</th>
                                <th>Action</th>
                            </tr>
                        </thead>

                        <tbody>
                        {% for r in rows %}
                            <tr>
                                <td>{{ r[0] }}</td>
                                <td>{{ r[1] }}</td>
                                <td>
                                    <span class="status {{ r[2] }}">
                                        {{ r[2] }}
                                    </span>
                                </td>
                                <td>{{ r[3] or '-' }}</td>
                                <td>
                                    {% if r[2] == 'REJECTED'
                                          and r[1] not in allowed %}
                                        <form method="POST"
                                              action="{{ url_for('approve') }}">
                                            <input type="hidden"
                                                   name="serial"
                                                   value="{{ r[1] }}">
                                            <button type="submit">
                                                Approve
                                            </button>
                                        </form>
                                    {% elif r[1] in allowed %}
                                        <span style="color:#76E99A">
                                            Approved
                                        </span>
                                    {% else %}
                                        —
                                    {% endif %}
                                </td>
                            </tr>
                        {% else %}
                            <tr>
                                <td colspan="5" class="empty">
                                    No USB activity recorded yet.
                                </td>
                            </tr>
                        {% endfor %}
                        </tbody>
                    </table>
                </div>

            </div>


            <div class="right">

                <div class="panel system">
                    <div class="shield">🛡</div>
                    <h3>System Status</h3>
                    <span class="online">● Portal Online</span>
                </div>

                <div class="panel">
                    <div class="panel-title">
                        <h3>⚡ Quick Actions</h3>
                    </div>

                    <div class="quick">
                        <a href="#activity">＋ &nbsp; Review USB Devices</a>
                        <a href="#whitelist">♢ &nbsp; View Whitelist</a>
                        <a href="{{ url_for('download_report') }}">
                            ⇩ &nbsp; Download Report
                        </a>
                    </div>
                </div>

            </div>

        </section>


        <section class="panel whitelist" id="whitelist">

            <div class="panel-title">
                <h3>♢ &nbsp; Approved Devices</h3>
                <span style="color:#D5A8FA;font-size:13px">
                    {{ approved }} devices
                </span>
            </div>

            {% for device in whitelist_rows %}
                <div class="device">
                    <div>
                        <strong>{{ device[0] }}</strong><br>
                        <small>Approved by: {{ device[1] or 'Admin' }}</small>
                    </div>
                    <span style="color:#76E99A">● Trusted</span>
                </div>
            {% else %}
                <div class="empty">
                    No approved devices yet.
                </div>
            {% endfor %}

        </section>

    </main>
</div>
"""


# =====================================================
# 9. MAIN DASHBOARD ROUTE
# =====================================================

@app.route("/")
def home():

    if not session.get("ok"):
        return redirect(url_for("login"))

    rows = q("""
        SELECT event_time, serial, status, reason
        FROM usb_log
        ORDER BY id DESC
        LIMIT 10
    """)

    whitelist_rows = q("""
        SELECT serial, approved_by
        FROM whitelist
        ORDER BY serial
    """)

    total_devices = q("""
        SELECT COUNT(DISTINCT serial)
        FROM usb_log
    """)[0][0]

    approved = q("""
        SELECT COUNT(DISTINCT serial)
        FROM whitelist
    """)[0][0]

    rejected = q("""
        SELECT COUNT(DISTINCT serial)
        FROM usb_log
        WHERE status = 'REJECTED'
        AND serial NOT IN (
            SELECT serial FROM whitelist
        )
    """)[0][0]

    pending = q("""
        SELECT COUNT(DISTINCT serial)
        FROM usb_log
        WHERE status = 'PENDING'
    """)[0][0]

    allowed = {r[0] for r in whitelist_rows}

    return render_template_string(
        PAGE,
        rows=rows,
        whitelist_rows=whitelist_rows,
        allowed=allowed,
        total_devices=total_devices,
        approved=approved,
        rejected=rejected,
        pending=pending,
        username=session.get("username", "Admin")
    )


# =====================================================
# 10. APPROVE USB DEVICE
# =====================================================

@app.route("/approve", methods=["POST"])
def approve():

    if not session.get("ok"):
        return redirect(url_for("login"))

    serial = request.form.get("serial", "").strip()

    if not serial:
        flash("Invalid device serial number.")
        return redirect(url_for("home"))

    q("""
        INSERT IGNORE INTO whitelist (serial, approved_by)
        VALUES (%s, %s)
    """, (serial, session.get("username", "Admin")),
         fetch=False)

    flash(f"Access granted to {serial}.")

    return redirect(url_for("home"))


# =====================================================
# 11. DOWNLOAD CSV REPORT
# =====================================================

@app.route("/report")
def download_report():

    if not session.get("ok"):
        return redirect(url_for("login"))

    rows = q("""
        SELECT event_time, serial, status, reason
        FROM usb_log
        ORDER BY id DESC
    """)

    output = io.StringIO()
    writer = csv.writer(output)

    writer.writerow([
        "Time",
        "Serial Number",
        "Status",
        "Reason"
    ])

    writer.writerows(rows)

    return Response(
        output.getvalue(),
        mimetype="text/csv",
        headers={
            "Content-Disposition":
            "attachment; filename=portwitness_report.csv"
        }
    )


# =====================================================
# 12. LOGOUT
# =====================================================

@app.route("/logout")
def logout():

    session.clear()
    return redirect(url_for("login"))


# =====================================================
# 13. START APPLICATION
# =====================================================

if __name__ == "__main__":

    try:
        initialize_database()
        print("PortWitness database connected successfully!")
        print("Admin accounts table ready.")

        app.run(
            host="127.0.0.1",
            port=5000,
            debug=True
        )

    except mysql.connector.Error as e:
        print("Database connection failed!")
        print("Check MySQL service, password and database.")
        print("Error:", e)