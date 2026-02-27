"""
login.py — SafeShield AI Login Gate
Run this instead of app.py:
    python -m streamlit run login.py --browser.gatherUsageStats false

This file is completely standalone — it does NOT modify app.py or any module.
On successful login, it imports and runs app.py in the same session.
"""

import sys, os
sys.path.insert(0, os.path.dirname(__file__))

import streamlit as st

# ── Page config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="SafeShield AI — Login",
    page_icon="🛡️",
    layout="centered",
    initial_sidebar_state="collapsed",
)

# ── Credentials store ─────────────────────────────────────────────────────────
# Add / remove users here. Passwords are plain-text for demo purposes.
# For production, use hashed passwords (bcrypt / hashlib).
USERS = {
    "admin":   "safeshield123",
    "member1": "pii@detect",
    "member2": "ocr@handle",
    "member3": "redact@ui",
    "demo":    "demo1234",
}

# ── Session state init ────────────────────────────────────────────────────────
if "authenticated" not in st.session_state:
    st.session_state["authenticated"] = False
if "login_attempts" not in st.session_state:
    st.session_state["login_attempts"] = 0
if "logged_user" not in st.session_state:
    st.session_state["logged_user"] = ""

# ── If already logged in → run the main app ──────────────────────────────────
if st.session_state["authenticated"]:
    # Hide the login UI completely and hand off to app.py
    exec(open(os.path.join(os.path.dirname(__file__), "app.py"),
              encoding="utf-8").read())
    st.stop()

# ── CSS ───────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Syne:wght@400;700;800&family=DM+Mono:wght@300;400;500&display=swap');

/* ── Reset & base ── */
html, body, [class*="css"] {
    font-family: 'DM Mono', monospace;
    background: #060a12 !important;
}

.stApp {
    background: #060a12 !important;
    min-height: 100vh;
}

/* ── Animated background grid ── */
.stApp::before {
    content: '';
    position: fixed;
    inset: 0;
    background-image:
        linear-gradient(rgba(99,102,241,0.06) 1px, transparent 1px),
        linear-gradient(90deg, rgba(99,102,241,0.06) 1px, transparent 1px);
    background-size: 48px 48px;
    pointer-events: none;
    z-index: 0;
}

/* ── Glow orbs ── */
.stApp::after {
    content: '';
    position: fixed;
    top: -20%;
    left: -10%;
    width: 60%;
    height: 60%;
    background: radial-gradient(circle, rgba(99,102,241,0.12) 0%, transparent 70%);
    pointer-events: none;
    z-index: 0;
    animation: orb-drift 8s ease-in-out infinite;
}

@keyframes orb-drift {
    0%,100% { transform: translate(0,0); }
    50%      { transform: translate(40px, 30px); }
}

/* ── Hide streamlit chrome ── */
#MainMenu, footer, header { visibility: hidden; }
.block-container {
    padding-top: 0 !important;
    position: relative;
    z-index: 1;
}

/* ── Login wrapper ── */
.login-wrapper {
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    min-height: 100vh;
    padding: 2rem 1rem;
}

/* ── Brand section ── */
.brand {
    text-align: center;
    margin-bottom: 2.5rem;
    animation: brand-in 0.7s cubic-bezier(0.16,1,0.3,1) both;
}

@keyframes brand-in {
    0%  { opacity:0; transform: translateY(-24px); }
    100%{ opacity:1; transform: translateY(0); }
}

.brand-icon {
    font-size: 3.5rem;
    display: block;
    margin-bottom: 0.6rem;
    filter: drop-shadow(0 0 24px rgba(99,102,241,0.8));
    animation: icon-pulse 3s ease-in-out infinite;
}

@keyframes icon-pulse {
    0%,100% { filter: drop-shadow(0 0 20px rgba(99,102,241,0.7)); transform: scale(1); }
    50%     { filter: drop-shadow(0 0 40px rgba(99,102,241,1)); transform: scale(1.05); }
}

.brand-name {
    font-family: 'Syne', sans-serif;
    font-size: 2.6rem;
    font-weight: 800;
    letter-spacing: -1px;
    background: linear-gradient(135deg, #e0e7ff 0%, #818cf8 50%, #c7d2fe 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    display: block;
    line-height: 1.1;
}

.brand-sub {
    color: #475569;
    font-size: 0.8rem;
    letter-spacing: 3px;
    text-transform: uppercase;
    margin-top: 0.5rem;
    display: block;
}

/* ── Card ── */
.login-card {
    width: 100%;
    max-width: 420px;
    background: linear-gradient(145deg, #0d1526 0%, #0a0f1e 100%);
    border: 1px solid #1e2d4a;
    border-radius: 20px;
    padding: 2.5rem 2.5rem 2rem;
    box-shadow:
        0 0 0 1px rgba(99,102,241,0.08),
        0 24px 64px rgba(0,0,0,0.6),
        inset 0 1px 0 rgba(255,255,255,0.06);
    animation: card-in 0.7s cubic-bezier(0.16,1,0.3,1) 0.1s both;
}

@keyframes card-in {
    0%  { opacity:0; transform: translateY(32px) scale(0.97); }
    100%{ opacity:1; transform: translateY(0) scale(1); }
}

.card-title {
    font-family: 'Syne', sans-serif;
    font-size: 1.25rem;
    font-weight: 700;
    color: #e2e8f0;
    margin-bottom: 0.3rem;
}

.card-subtitle {
    color: #475569;
    font-size: 0.78rem;
    margin-bottom: 2rem;
    letter-spacing: 0.3px;
}

/* ── Input fields ── */
.stTextInput > label {
    color: #64748b !important;
    font-size: 0.75rem !important;
    letter-spacing: 1.5px !important;
    text-transform: uppercase !important;
    font-family: 'DM Mono', monospace !important;
}

.stTextInput > div > div > input {
    background: #0a0f1e !important;
    border: 1.5px solid #1e2d4a !important;
    border-radius: 10px !important;
    color: #e2e8f0 !important;
    font-family: 'DM Mono', monospace !important;
    font-size: 0.9rem !important;
    padding: 0.65rem 1rem !important;
    transition: all 0.25s ease !important;
    caret-color: #6366f1;
}

.stTextInput > div > div > input:focus {
    border-color: #6366f1 !important;
    box-shadow: 0 0 0 3px rgba(99,102,241,0.15),
                0 0 20px rgba(99,102,241,0.1) !important;
    outline: none !important;
}

.stTextInput > div > div > input::placeholder {
    color: #2d3a52 !important;
}

/* ── Login button ── */
.stButton > button {
    width: 100% !important;
    background: linear-gradient(135deg, #4f46e5 0%, #7c3aed 100%) !important;
    color: #fff !important;
    border: none !important;
    border-radius: 10px !important;
    padding: 0.75rem !important;
    font-family: 'Syne', sans-serif !important;
    font-weight: 700 !important;
    font-size: 0.95rem !important;
    letter-spacing: 1px !important;
    text-transform: uppercase !important;
    cursor: pointer !important;
    transition: all 0.3s cubic-bezier(0.34,1.56,0.64,1) !important;
    box-shadow: 0 4px 20px rgba(99,102,241,0.3) !important;
    margin-top: 0.5rem !important;
}

.stButton > button:hover {
    transform: translateY(-2px) !important;
    box-shadow: 0 8px 30px rgba(99,102,241,0.5) !important;
    background: linear-gradient(135deg, #5b52f5 0%, #8b4cf5 100%) !important;
}

.stButton > button:active {
    transform: translateY(0px) scale(0.98) !important;
}

/* ── Error / success alerts ── */
.stAlert {
    border-radius: 10px !important;
    font-family: 'DM Mono', monospace !important;
    font-size: 0.82rem !important;
}

/* ── Divider ── */
.divider {
    display: flex;
    align-items: center;
    gap: 1rem;
    margin: 1.5rem 0;
}
.divider-line {
    flex: 1;
    height: 1px;
    background: #1e2d4a;
}
.divider-text {
    color: #2d3a52;
    font-size: 0.7rem;
    letter-spacing: 2px;
    text-transform: uppercase;
    white-space: nowrap;
}

/* ── Demo credentials hint ── */
.demo-hint {
    background: rgba(99,102,241,0.06);
    border: 1px solid rgba(99,102,241,0.15);
    border-radius: 10px;
    padding: 0.9rem 1rem;
    margin-top: 1.2rem;
    font-size: 0.75rem;
    color: #475569;
    line-height: 1.8;
}
.demo-hint strong { color: #6366f1; }

/* ── Footer ── */
.login-footer {
    text-align: center;
    margin-top: 2rem;
    color: #1e2d4a;
    font-size: 0.7rem;
    letter-spacing: 1px;
    animation: card-in 0.7s cubic-bezier(0.16,1,0.3,1) 0.3s both;
}

/* ── Security badges ── */
.badges {
    display: flex;
    justify-content: center;
    gap: 0.6rem;
    flex-wrap: wrap;
    margin-top: 1rem;
}
.badge {
    background: rgba(99,102,241,0.08);
    border: 1px solid rgba(99,102,241,0.15);
    border-radius: 20px;
    padding: 0.2rem 0.7rem;
    font-size: 0.65rem;
    color: #475569;
    letter-spacing: 0.5px;
}

/* ── Shake animation for wrong password ── */
@keyframes shake {
    0%,100% { transform: translateX(0); }
    20%     { transform: translateX(-8px); }
    40%     { transform: translateX(8px); }
    60%     { transform: translateX(-6px); }
    80%     { transform: translateX(6px); }
}
.shake { animation: shake 0.4s ease; }
</style>
""", unsafe_allow_html=True)

# ── Layout ────────────────────────────────────────────────────────────────────
st.markdown('<div class="login-wrapper">', unsafe_allow_html=True)

# Brand
st.markdown("""
<div class="brand">
    <span class="brand-icon">🛡️</span>
    <span class="brand-name">SafeShield AI</span>
    <span class="brand-sub">AI Redaction Project · Secure Access</span>
</div>
""", unsafe_allow_html=True)

# Card open
st.markdown("""
<div class="login-card">
    <div class="card-title">Welcome back</div>
    <div class="card-subtitle">Sign in to access the PII Redaction dashboard</div>
</div>
""", unsafe_allow_html=True)

# ── Login form ────────────────────────────────────────────────────────────────
# Max attempts guard
MAX_ATTEMPTS = 5
locked = st.session_state["login_attempts"] >= MAX_ATTEMPTS

if locked:
    st.error("🔒 Too many failed attempts. Please restart the app.")
    st.stop()

# Show attempt warning
if st.session_state["login_attempts"] > 0:
    remaining = MAX_ATTEMPTS - st.session_state["login_attempts"]
    st.warning(f"⚠️ Invalid credentials. {remaining} attempt(s) remaining.")

username = st.text_input("Username", placeholder="Enter your username", key="login_user")
password = st.text_input("Password", placeholder="Enter your password",
                          type="password", key="login_pass")

login_clicked = st.button("🔐  Sign In", use_container_width=True)

if login_clicked:
    if not username.strip() or not password.strip():
        st.error("Please enter both username and password.")
    elif username in USERS and USERS[username] == password:
        # ✅ Success
        st.session_state["authenticated"] = True
        st.session_state["logged_user"]   = username
        st.session_state["login_attempts"] = 0
        st.success(f"✅ Welcome, **{username}**! Loading SafeShield AI…")
        st.balloons()
        st.rerun()
    else:
        # ❌ Fail
        st.session_state["login_attempts"] += 1
        st.error("❌ Invalid username or password.")

# Divider + demo hint
st.markdown("""
<div class="divider">
    <div class="divider-line"></div>
    <div class="divider-text">Demo Credentials</div>
    <div class="divider-line"></div>
</div>
<div class="demo-hint">
    <strong>admin</strong> / safeshield123 &nbsp;·&nbsp;
    <strong>demo</strong> / demo1234<br>
    <strong>member1</strong> / pii@detect &nbsp;·&nbsp;
    <strong>member2</strong> / ocr@handle &nbsp;·&nbsp;
    <strong>member3</strong> / redact@ui
</div>
""", unsafe_allow_html=True)

# Footer
st.markdown("""
<div class="login-footer">
    SafeShield AI v1.0 &nbsp;·&nbsp; GDPR · HIPAA · DPDP Act 2023<br>
    <div class="badges">
        <span class="badge">🔐 Encrypted</span>
        <span class="badge">🛡️ Privacy First</span>
        <span class="badge">⚡ AI Powered</span>
    </div>
</div>
""", unsafe_allow_html=True)
