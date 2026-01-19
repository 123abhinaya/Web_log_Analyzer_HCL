"""
Web Server Log Analyzer – Animated & Responsive UI
=================================================
• Animated Streamlit UI
• Iterative log processing
• Login / Register
• KPI dashboard
• Hourly, Daily analytics
• Pie chart for status distribution
"""

import streamlit as st
import re
import json
import random
import hashlib
import pandas as pd
from pathlib import Path
from collections import defaultdict
from datetime import datetime, timedelta
import time

# ============================================================
# PAGE CONFIG + CSS
# ============================================================

st.set_page_config(
    page_title="Log Analyzer",
    layout="wide",
    initial_sidebar_state="collapsed"
)

st.markdown("""
<style>
.metric-card {
    background: linear-gradient(135deg, #1f2937, #111827);
    padding: 20px;
    border-radius: 16px;
    text-align: center;
    color: white;
    animation: fadeIn 0.8s ease-in;
}
@keyframes fadeIn {
    from {opacity: 0; transform: translateY(10px);}
    to {opacity: 1; transform: translateY(0);}
}
.block-container {
    padding-top: 1rem;
}
</style>
""", unsafe_allow_html=True)

# ============================================================
# CONFIG
# ============================================================

USER_DB = "users.json"

LOG_PATTERN = re.compile(
    r'(?P<ip>\S+) \S+ \S+ \[(?P<timestamp>[^\]]+)\] '
    r'"(?P<method>\S+) (?P<endpoint>\S+) HTTP/\d\.\d" '
    r'(?P<status>\d+) (?P<size>\d+|-)'
)

# ============================================================
# AUTHENTICATION
# ============================================================

def load_users():
    if not Path(USER_DB).exists():
        return {}
    return json.loads(Path(USER_DB).read_text())

def save_users(users):
    Path(USER_DB).write_text(json.dumps(users, indent=2))

def hash_password(p):
    return hashlib.sha256(p.encode()).hexdigest()

def strong_password(p):
    return len(p) >= 8 and any(c.isupper() for c in p) and any(c.isdigit() for c in p)

def register_user(u, p, role="user"):
    users = load_users()
    if u in users:
        return False
    users[u] = {"password": hash_password(p), "role": role}
    save_users(users)
    return True

def authenticate_user(u, p):
    users = load_users()
    if u in users and users[u]["password"] == hash_password(p):
        return users[u]["role"]
    return None

# ============================================================
# LOG GENERATION
# ============================================================

def generate_logs(n):
    ips = ["192.168.1.1", "10.0.0.1", "172.16.0.1"]
    endpoints = ["/", "/login", "/products", "/checkout", "/api"]
    status_codes = [200, 201, 404, 500, 502]

    logs = []
    start = datetime.utcnow()

    for i in range(n):
        ts = (start + timedelta(seconds=i)).strftime("%d/%b/%Y:%H:%M:%S +0000")
        logs.append(
            f'{random.choice(ips)} - - [{ts}] '
            f'"GET {random.choice(endpoints)} HTTP/1.1" '
            f'{random.choice(status_codes)} {random.randint(0,5000)}'
        )
    return logs

# ============================================================
# ANALYSIS (ITERATIVE)
# ============================================================

def analyze_logs_iterative(logs, progress, status_placeholder):
    status_counts = defaultdict(int)
    per_hour = defaultdict(int)
    per_day = defaultdict(int)
    errors = 0

    batch = max(len(logs) // 100, 1)

    for i in range(0, len(logs), batch):
        for line in logs[i:i+batch]:
            match = LOG_PATTERN.match(line)
            if not match:
                errors += 1
                continue

            status = int(match.group("status"))
            status_counts[status] += 1

            ts = datetime.strptime(
                match.group("timestamp").split()[0],
                "%d/%b/%Y:%H:%M:%S"
            )

            per_hour[ts.replace(minute=0, second=0)] += 1
            per_day[ts.date()] += 1

        progress.progress(min((i + batch) / len(logs), 1.0))
        status_placeholder.info(
            f"Processing logs... {min(i + batch, len(logs))}/{len(logs)}"
        )
        time.sleep(0.03)

    hourly_df = pd.DataFrame(
        per_hour.items(), columns=["time", "requests"]
    ).set_index("time").sort_index()

    daily_df = pd.DataFrame(
        per_day.items(), columns=["date", "requests"]
    ).set_index("date").sort_index()

    return status_counts, hourly_df, daily_df, errors

# ============================================================
# UI STATE
# ============================================================

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

st.title("🚀 Web Server Log Analyzer")

# ============================================================
# LOGIN / REGISTER
# ============================================================

if not st.session_state.logged_in:
    tab1, tab2 = st.tabs(["🔐 Login", "📝 Register"])

    with tab1:
        u = st.text_input("Username")
        p = st.text_input("Password", type="password")
        if st.button("Login"):
            role = authenticate_user(u, p)
            if role:
                st.session_state.logged_in = True
                st.session_state.user = u
                st.session_state.role = role
                st.toast("Login successful 🎉")
                st.rerun()
            else:
                st.error("Invalid credentials")

    with tab2:
        ru = st.text_input("New Username")
        rp = st.text_input("New Password", type="password")
        role = st.selectbox("Role", ["user", "admin"])
        if st.button("Create Account"):
            if not strong_password(rp):
                st.error("Password must be strong")
            elif register_user(ru, rp, role):
                st.success("Account created! Please login.")
            else:
                st.error("Username exists")

# ============================================================
# MAIN DASHBOARD
# ============================================================

else:
    st.success(f"Welcome {st.session_state.user} ({st.session_state.role})")

    st.subheader("⚙️ Log Simulation")
    n = st.slider("Number of logs", 1000, 50000, 10000)

    if st.button("▶ Start Analysis"):
        logs = generate_logs(n)
        progress = st.progress(0.0)
        status_placeholder = st.empty()

        with st.spinner("Analyzing logs in real time..."):
            counts, hourly_df, daily_df, errors = analyze_logs_iterative(
                logs, progress, status_placeholder
            )

        st.toast("Analysis completed ✅")

        # KPI CARDS
        c1, c2, c3 = st.columns(3)
        c1.markdown(
            f"<div class='metric-card'>Total Logs<br><h2>{n}</h2></div>",
            unsafe_allow_html=True
        )
        c2.markdown(
            f"<div class='metric-card'>Errors<br><h2>{errors}</h2></div>",
            unsafe_allow_html=True
        )
        c3.markdown(
            f"<div class='metric-card'>Status Codes<br><h2>{len(counts)}</h2></div>",
            unsafe_allow_html=True
        )

        # PIE CHART
        st.subheader("🥧 Status Code Distribution")
        pie_df = pd.DataFrame(
            {"Status Code": counts.keys(), "Count": counts.values()}
        ).set_index("Status Code")
        st.pyplot(
            pie_df.plot.pie(
                y="Count",
                autopct="%1.1f%%",
                legend=False,
                figsize=(5,5)
            ).figure
        )

        # HOURLY & DAILY
        st.subheader("⏱ Hourly Aggregation")
        st.bar_chart(hourly_df)

        st.subheader("📅 Daily Aggregation")
        st.bar_chart(daily_df)

    if st.button("Logout"):
        st.session_state.logged_in = False
        st.rerun()
