"""
app.py — AI PII Redactor
Streamlit web interface — Member 3 (UI)
Run: streamlit run app.py
"""

import sys, os
sys.path.insert(0, os.path.dirname(__file__))

import json
import streamlit as st
import pandas as pd
from fpdf import FPDF

from modules.pii_detector    import detect_all_pii, SPACY_AVAILABLE
from modules.ocr_handler     import extract_text, is_ocr_available, is_pdf_available
from modules.redactor        import redact_text, calculate_risk, RISK_COLORS
from modules.report_generator import generate_report, report_to_json, get_accuracy_summary
from PIL import Image
from modules.image_redactor import redact_image, image_to_bytes

LOGO_B64 = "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"


# ── Authentication ───────────────────────────────────────────────────────────
_USERS = {
    "admin":   "safeshield123",
    "member1": "pii@detect",
    "member2": "ocr@handle",
    "member3": "redact@ui",
    "demo":    "demo1234",
}

if "authenticated" not in st.session_state:
    st.session_state["authenticated"] = False
    st.session_state["current_user"]  = ""
if "login_attempts" not in st.session_state:
    st.session_state["login_attempts"] = 0

if not st.session_state["authenticated"]:
    st.set_page_config(
        page_title="SafeShield AI — Secure Login",
        page_icon="🛡️",
        layout="centered",
        initial_sidebar_state="collapsed",
    )
    st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Syne:wght@600;700;800&family=Inter:wght@300;400;500;600&display=swap');

* { box-sizing: border-box; }
html, body, [class*="css"] { font-family: 'Inter', sans-serif !important; }
.stApp {
    background: radial-gradient(ellipse at 20% 50%, #0d1b3e 0%, #060a12 50%, #0a0f1e 100%) !important;
    min-height: 100vh;
}
/* animated grid */
.stApp::before {
    content: '';
    position: fixed; inset: 0;
    background-image:
        linear-gradient(rgba(59,130,246,0.04) 1px, transparent 1px),
        linear-gradient(90deg, rgba(59,130,246,0.04) 1px, transparent 1px);
    background-size: 60px 60px;
    pointer-events: none; z-index: 0;
    animation: gridMove 20s linear infinite;
}
@keyframes gridMove { 0%{background-position:0 0;} 100%{background-position:60px 60px;} }
/* floating particles */
.stApp::after {
    content: '';
    position: fixed; inset: 0;
    background:
        radial-gradient(circle at 15% 25%, rgba(99,102,241,0.12) 0%, transparent 40%),
        radial-gradient(circle at 85% 75%, rgba(59,130,246,0.10) 0%, transparent 40%),
        radial-gradient(circle at 50% 50%, rgba(139,92,246,0.06) 0%, transparent 60%);
    pointer-events: none; z-index: 0;
}
#MainMenu, footer, header { visibility: hidden; }
section[data-testid="stSidebar"] { display: none !important; }
.block-container {
    padding-top: 2rem !important;
    max-width: 480px !important;
    position: relative; z-index: 1;
}
/* card */
.login-card {
    background: linear-gradient(135deg, rgba(15,23,42,0.95) 0%, rgba(10,15,30,0.98) 100%);
    border: 1px solid rgba(99,102,241,0.2);
    border-radius: 24px;
    padding: 2.5rem 2.5rem 2rem;
    box-shadow:
        0 25px 60px rgba(0,0,0,0.5),
        0 0 0 1px rgba(99,102,241,0.08),
        inset 0 1px 0 rgba(255,255,255,0.05);
    backdrop-filter: blur(20px);
    margin-bottom: 1.5rem;
}
.brand-wrap { text-align: center; margin-bottom: 2rem; }
.brand-logo {
    width: 96px; height: 96px; object-fit: contain;
    border-radius: 20px;
    display: block; margin: 0 auto 1rem;
    filter: drop-shadow(0 0 20px rgba(99,102,241,0.6));
    animation: logoPulse 3s ease-in-out infinite;
}
@keyframes logoPulse {
    0%,100% { filter: drop-shadow(0 0 15px rgba(99,102,241,0.5)); transform: scale(1); }
    50%      { filter: drop-shadow(0 0 35px rgba(99,102,241,0.9)); transform: scale(1.03); }
}
.brand-name {
    font-family: 'Syne', sans-serif !important;
    font-size: 2rem; font-weight: 800;
    background: linear-gradient(135deg, #e0e7ff 0%, #818cf8 50%, #60a5fa 100%);
    -webkit-background-clip: text; -webkit-text-fill-color: transparent;
    background-clip: text; display: block; letter-spacing: -0.5px;
    margin-bottom: 0.3rem;
}
.brand-tagline {
    color: #475569; font-size: 0.72rem;
    letter-spacing: 2.5px; text-transform: uppercase;
    display: block;
}
.section-label {
    color: #64748b !important; font-size: 0.7rem !important;
    letter-spacing: 2px !important; text-transform: uppercase !important;
    font-weight: 600 !important; margin-bottom: 0.3rem;
    font-family: 'Inter', sans-serif !important;
}
/* inputs */
.stTextInput > label { display: none !important; }
.stTextInput > div > div > input {
    background: rgba(15,23,42,0.8) !important;
    border: 1.5px solid rgba(51,65,85,0.8) !important;
    border-radius: 12px !important;
    color: #e2e8f0 !important;
    font-family: 'Inter', sans-serif !important;
    font-size: 0.9rem !important;
    padding: 0.7rem 1rem !important;
    transition: all 0.25s ease !important;
    caret-color: #818cf8;
}
.stTextInput > div > div > input:focus {
    border-color: #6366f1 !important;
    background: rgba(99,102,241,0.05) !important;
    box-shadow: 0 0 0 3px rgba(99,102,241,0.12) !important;
}
.stTextInput > div > div > input::placeholder { color: #334155 !important; }
/* sign-in button */
.stButton > button {
    width: 100% !important;
    background: linear-gradient(135deg, #4f46e5 0%, #6366f1 50%, #818cf8 100%) !important;
    color: #fff !important; border: none !important;
    border-radius: 12px !important;
    font-family: 'Syne', sans-serif !important;
    font-weight: 700 !important; font-size: 0.95rem !important;
    letter-spacing: 0.5px !important;
    padding: 0.65rem !important;
    transition: all 0.3s ease !important;
    box-shadow: 0 4px 20px rgba(99,102,241,0.35) !important;
    margin-top: 0.5rem !important;
}
.stButton > button:hover {
    transform: translateY(-2px) !important;
    box-shadow: 0 8px 32px rgba(99,102,241,0.55) !important;
    background: linear-gradient(135deg, #4338ca 0%, #4f46e5 50%, #6366f1 100%) !important;
}
.stButton > button:active { transform: translateY(0px) !important; }
/* divider */
.divider {
    display: flex; align-items: center; gap: 1rem;
    margin: 1.2rem 0; color: #1e293b; font-size: 0.72rem;
    letter-spacing: 1px; text-transform: uppercase;
}
.divider::before, .divider::after {
    content: ''; flex: 1;
    border-top: 1px solid rgba(51,65,85,0.5);
}
/* credentials box */
.creds-box {
    background: rgba(99,102,241,0.04);
    border: 1px solid rgba(99,102,241,0.12);
    border-radius: 12px;
    padding: 1rem 1.2rem;
    font-size: 0.75rem; color: #475569;
    line-height: 1.9;
}
.creds-box b { color: #818cf8; font-weight: 600; }
.creds-box .creds-title {
    color: #4b5563; font-size: 0.68rem;
    letter-spacing: 2px; text-transform: uppercase;
    display: block; margin-bottom: 0.5rem; font-weight: 600;
}
/* badges */
.badge-row {
    display: flex; justify-content: center;
    gap: 0.6rem; flex-wrap: wrap;
    margin-top: 1.2rem;
}
.badge {
    background: rgba(15,23,42,0.6);
    border: 1px solid rgba(51,65,85,0.4);
    border-radius: 20px; padding: 0.22rem 0.7rem;
    font-size: 0.63rem; color: #475569;
    display: flex; align-items: center; gap: 0.3rem;
}
.footer-note {
    text-align: center; color: #1e293b;
    font-size: 0.65rem; letter-spacing: 1px;
    margin-top: 1rem;
}
/* alert overrides */
[data-testid="stAlert"] {
    border-radius: 10px !important;
    font-family: 'Inter', sans-serif !important;
    font-size: 0.82rem !important;
    margin-bottom: 0.8rem !important;
}
</style>""", unsafe_allow_html=True)

    # ── Brand header
    st.markdown(f"""
<div class="login-card">
  <div class="brand-wrap">
    <img src="data:image/png;base64,{LOGO_B64}" class="brand-logo" alt="SafeShield"/>
    <span class="brand-name">SafeShield AI</span>
    <span class="brand-tagline">AI Redaction Platform &nbsp;·&nbsp; Secure Access</span>
  </div>
""", unsafe_allow_html=True)

    # ── Attempt warnings
    if st.session_state["login_attempts"] >= 5:
        st.error("🔒 Account locked — too many failed attempts. Please restart.")
        st.markdown("</div>", unsafe_allow_html=True)
        st.stop()
    elif st.session_state["login_attempts"] == 4:
        st.error("⚠️ Last attempt before lockout!")
    elif st.session_state["login_attempts"] > 0:
        remaining = 5 - st.session_state["login_attempts"]
        st.warning(f"⚠️ Invalid credentials — {remaining} attempt(s) remaining.")

    # ── Form fields
    st.markdown('<p class="section-label">Username</p>', unsafe_allow_html=True)
    username = st.text_input("u", placeholder="Enter your username", key="_ss_user", label_visibility="collapsed")
    st.markdown('<p class="section-label" style="margin-top:0.8rem">Password</p>', unsafe_allow_html=True)
    password = st.text_input("p", placeholder="Enter your password", type="password", key="_ss_pass", label_visibility="collapsed")

    st.markdown("</div>", unsafe_allow_html=True)  # close card

    if st.button("🔐  Sign In to SafeShield AI", use_container_width=True):
        if not username.strip() or not password.strip():
            st.error("Please fill in both fields.")
        elif username in _USERS and _USERS[username] == password:
            st.session_state["authenticated"] = True
            st.session_state["current_user"]  = username
            st.session_state["login_attempts"] = 0
            st.rerun()
        else:
            st.session_state["login_attempts"] += 1
            st.error("❌ Invalid username or password.")

    # ── Demo credentials
    st.markdown("""
<div class="creds-box">
  <span class="creds-title">🔑 Demo Credentials</span>
  <b>admin</b> / safeshield123 &nbsp;&nbsp;·&nbsp;&nbsp; <b>demo</b> / demo1234<br>
  <b>member1</b> / pii@detect &nbsp;&nbsp;·&nbsp;&nbsp; <b>member2</b> / ocr@handle &nbsp;&nbsp;·&nbsp;&nbsp; <b>member3</b> / redact@ui
</div>
<div class="badge-row">
  <span class="badge">🔐 AES-256 Encrypted</span>
  <span class="badge">🛡️ Privacy First</span>
  <span class="badge">⚡ AI Powered</span>
  <span class="badge">🇮🇳 DPDP Act 2023</span>
</div>
<div class="footer-note">SafeShield AI v1.0 &nbsp;·&nbsp; GDPR · HIPAA Compliant</div>
""", unsafe_allow_html=True)
    st.stop()

# ─────────────────────────────────────────────────────────────────────────────
# ── Page Config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="SafeShield AI",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Helper Functions ──────────────────────────────────────────────────────────
def get_file_icon(filename):
    """Get emoji icon based on file type"""
    ext = filename.lower().split('.')[-1]
    icons = {
        'pdf': '📄', 'txt': '📝', 'jpg': '🖼️', 'jpeg': '🖼️', 
        'png': '🖼️', 'bmp': '🖼️'
    }
    return icons.get(ext, '📁')

def format_file_size(size_bytes):
    """Format bytes to human readable format"""
    if size_bytes < 1024:
        return f"{size_bytes} B"
    elif size_bytes < 1024 * 1024:
        return f"{size_bytes / 1024:.1f} KB"
    else:
        return f"{size_bytes / (1024 * 1024):.1f} MB"

def generate_pdf_bytes(text: str) -> bytes:
    """Unicode-safe PDF — drop-in fix for Latin-1-only FPDF.

    Split on a proper "\\n" and replace characters that cannot be
    encoded in Latin-1 with a placeholder so FPDF does not raise.
    """
    safe_lines = []
    for line in text.split(chr(10)):
        # replace non-Latin-1 characters with a placeholder
        safe_chars = []
        for ch in line:
            try:
                ch.encode("latin-1")
                safe_chars.append(ch)
            except UnicodeEncodeError:
                safe_chars.append("?")
        safe_lines.append("".join(safe_chars))

    pdf = FPDF()
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()
    pdf.set_font("Courier", size=10)
    for line in safe_lines:
        try:
            pdf.multi_cell(0, 5, line)
        except Exception:
            pdf.multi_cell(0, 5, "[encoding error]")

    raw = pdf.output(dest="S")
    # ensure bytes
    if isinstance(raw, str):
        return raw.encode("latin-1", "replace")
    return raw

def display_progress_steps():
    """Display detection progress steps"""
    st.markdown("""
    <div style="padding: 1rem; background: rgba(15, 23, 42, 0.5); border-radius: 12px; border: 1px solid #334155; margin: 1rem 0;">
        <div style="font-weight: 600; color: #e2e8f0; margin-bottom: 0.8rem;">Detection Progress</div>
        <div class="progress-step">
            <div class="progress-step-icon active">1</div>
            <div class="progress-step-text active">Analyzing text patterns…</div>
        </div>
        <div style="margin-left: 28px; height: 16px; margin-bottom: 0.4rem; border-left: 2px solid #334155;"></div>
        <div class="progress-step">
            <div class="progress-step-icon">2</div>
            <div class="progress-step-text">Running NER engines…</div>
        </div>
        <div style="margin-left: 28px; height: 16px; margin-bottom: 0.4rem; border-left: 2px solid #334155;"></div>
        <div class="progress-step">
            <div class="progress-step-icon">3</div>
            <div class="progress-step-text">Generating report…</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

def display_risk_with_tooltip(risk_level, risk_color):
    """Display risk level with tooltip"""
    risk_descriptions = {
        "LOW": "Minimal PII detected. Safe to process.",
        "MEDIUM": "Moderate PII detected. Review before sharing.",
        "HIGH": "Significant PII detected. Requires immediate redaction.",
        "CRITICAL": "Critical PII detected. Handle with extreme caution!"
    }
    description = risk_descriptions.get(risk_level, "Unknown risk level")
    
    return f"""
    <div class="tooltip-wrapper">
        <span style="color: {risk_color}; font-weight: 700; cursor: help;">{risk_level}</span>
        <div class="tooltip">{description}</div>
    </div>
    """



# ── Custom CSS ────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;700&family=Space+Grotesk:wght@400;500;700&display=swap');

html, body, [class*="css"] {
    font-family: 'Space Grotesk', sans-serif;
}

/* ── MAIN HEADER WITH CREATIVE GRADIENT ANIMATION ── */
.main-header {
    background: linear-gradient(135deg, #0f172a 0%, #1e1b4b 50%, #0f172a 100%);
    padding: 3.5rem 3rem;
    border-radius: 24px;
    margin-bottom: 2.5rem;
    border: 2px solid #334155;
    position: relative;
    overflow: hidden;
    box-shadow: 0 10px 40px rgba(99, 102, 241, 0.12), 
                0 0 2px rgba(236, 72, 153, 0.25),
                inset 0 1px 0 rgba(255, 255, 255, 0.08);
    backdrop-filter: blur(10px);
    transition: all 0.6s ease;
}

.main-header:hover {
    border-color: #6366f1;
    box-shadow: 0 15px 50px rgba(99, 102, 241, 0.15), 
                0 0 3px rgba(236, 72, 153, 0.3),
                inset 0 1px 0 rgba(255, 255, 255, 0.12);
}

.main-header::before {
    content: '';
    position: absolute;
    top: -50%;
    left: -50%;
    width: 200%;
    height: 200%;
    background: radial-gradient(circle at 30% 50%, rgba(99,102,241,0.25) 0%, transparent 50%),
                radial-gradient(circle at 70% 50%, rgba(236,72,153,0.15) 0%, transparent 50%);
    pointer-events: none;
    animation: gradient-shift 12s ease infinite;
}

.main-header::after {
    content: '';
    position: absolute;
    top: 0;
    right: -50%;
    width: 100%;
    height: 100%;
    background: linear-gradient(90deg, transparent, rgba(99, 102, 241, 0.1), transparent);
    animation: shimmer 3s ease infinite;
    pointer-events: none;
}

@keyframes gradient-shift {
    0%, 100% { transform: translate(0, 0); }
    50% { transform: translate(15px, -15px); }
}

@keyframes shimmer {
    0% { transform: translateX(-100%); }
    100% { transform: translateX(100%); }
}

.main-header h1 {
    background: linear-gradient(135deg, #f1f5fe 0%, #a5f3fc 50%, #c7d2fe 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    font-size: 3rem;
    font-weight: 900;
    margin: 0 0 0.8rem 0;
    letter-spacing: -1px;
    position: relative;
    z-index: 1;
    animation: title-fade 0.8s ease-out;
}

@keyframes title-fade {
    0% { opacity: 0; transform: translateY(-20px); }
    100% { opacity: 1; transform: translateY(0); }
}

.main-header h1 .logo {
    display: inline-block;
    animation: bounce-smooth 2.5s ease-in-out infinite;
    margin-right: 0.3rem;
}

@keyframes bounce-smooth {
    0%, 100% { transform: translateY(0); }
    50% { transform: translateY(-8px); }
}

.main-header p {
    color: #e2e8f0;
    margin: 0;
    font-size: 1.15rem;
    font-weight: 500;
    position: relative;
    z-index: 1;
    letter-spacing: 0.3px;
    animation: subtitle-fade 0.8s ease-out 0.2s both;
}

@keyframes subtitle-fade {
    0% { opacity: 0; transform: translateY(10px); }
    100% { opacity: 1; transform: translateY(0); }
}

/* ── STAT CARDS WITH HOVER EFFECTS ── */
.stat-card {
    background: linear-gradient(135deg, #1e293b 0%, #0f172a 100%);
    border: 1.5px solid #334155;
    border-radius: 16px;
    padding: 1.5rem 1.8rem;
    text-align: center;
    transition: all 0.4s cubic-bezier(0.23, 1, 0.320, 1);
    position: relative;
    overflow: hidden;
    box-shadow: 0 4px 15px rgba(0, 0, 0, 0.3),
                inset 0 1px 0 rgba(255, 255, 255, 0.1);
}

.stat-card::before {
    content: '';
    position: absolute;
    top: 0;
    left: -100%;
    width: 100%;
    height: 100%;
    background: linear-gradient(90deg, transparent, rgba(99, 102, 241, 0.2), transparent);
    transition: left 0.6s;
    pointer-events: none;
}

.stat-card:hover {
    transform: translateY(-8px) scale(1.02);
    border-color: #6366f1;
    box-shadow: 0 8px 25px rgba(99, 102, 241, 0.15),
                0 15px 35px rgba(99, 102, 241, 0.08),
                inset 0 1px 0 rgba(255, 255, 255, 0.15);
    background: linear-gradient(135deg, #312e81 0%, #1e2a4f 100%);
}

.stat-card:hover::before {
    left: 100%;
}

.stat-card .number {
    font-size: 2.5rem;
    font-weight: 800;
    background: linear-gradient(135deg, #6366f1 0%, #a78bfa 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    font-family: 'JetBrains Mono', monospace;
    line-height: 1;
    margin-bottom: 0.3rem;
}
.stat-card .label {
    color: #cbd5e1;
    font-size: 0.9rem;
    font-weight: 600;
    letter-spacing: 0.5px;
    margin-top: 0.6rem;
}

/* ── RISK BADGE WITH GLOW ── */
.risk-badge {
    display: inline-block;
    padding: 0.5rem 1.5rem;
    border-radius: 50px;
    font-weight: 700;
    font-size: 1rem;
    letter-spacing: 0.5px;
    white-space: nowrap;
    box-shadow: 0 4px 15px rgba(99, 102, 241, 0.3);
    transition: all 0.3s ease;
}

.risk-badge:hover {
    transform: scale(1.08);
    box-shadow: 0 6px 25px rgba(99, 102, 241, 0.4);
}

/* ── PII TAGS WITH BETTER STYLING ── */
.pii-tag {
    display: inline-block;
    background: linear-gradient(135deg, #312e81 0%, #4c1d95 100%);
    color: #e0e7ff;
    border: 1px solid #6366f1;
    border-radius: 8px;
    padding: 4px 12px;
    font-size: 0.8rem;
    font-weight: 600;
    font-family: 'JetBrains Mono', monospace;
    margin: 4px;
    transition: all 0.2s ease;
    box-shadow: 0 2px 8px rgba(99, 102, 241, 0.2);
}

.pii-tag:hover {
    background: linear-gradient(135deg, #4c1d95 0%, #5b21b6 100%);
    box-shadow: 0 4px 12px rgba(99, 102, 241, 0.3);
    transform: translateY(-2px);
}

/* ── SECTION TITLE WITH UNDERLINE ANIMATION ── */
.section-title {
    font-size: 1.2rem;
    font-weight: 700;
    background: linear-gradient(90deg, #e2e8f0 0%, #cbd5e1 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    margin-bottom: 1rem;
    padding-bottom: 0.8rem;
    position: relative;
    border-bottom: 2px solid #334155;
}

.section-title::after {
    content: '';
    position: absolute;
    bottom: -2px;
    left: 0;
    height: 2px;
    background: linear-gradient(90deg, #6366f1 0%, #a78bfa 100%);
    width: 0;
    transition: width 0.4s cubic-bezier(0.23, 1, 0.320, 1);
}

/* ── INFO & WARNING BOXES WITH GLASSMORPHISM ── */
.info-box {
    background: rgba(15, 32, 39, 0.5);
    backdrop-filter: blur(10px);
    border: 1.5px solid #164e63;
    border-left: 4px solid #06b6d4;
    border-radius: 12px;
    padding: 1rem 1.3rem;
    color: #a5f3fc;
    font-size: 0.95rem;
    margin-bottom: 1rem;
    box-shadow: 0 4px 15px rgba(6, 182, 212, 0.1),
                inset 0 1px 0 rgba(255, 255, 255, 0.08);
    transition: all 0.3s ease;
}

.info-box:hover {
    border-color: #22d3ee;
    box-shadow: 0 6px 20px rgba(6, 182, 212, 0.2),
                inset 0 1px 0 rgba(255, 255, 255, 0.1);
}

.warn-box {
    background: rgba(28, 25, 23, 0.5);
    backdrop-filter: blur(10px);
    border: 1.5px solid #92400e;
    border-left: 4px solid #f59e0b;
    border-radius: 12px;
    padding: 1rem 1.3rem;
    color: #fcd34d;
    font-size: 0.95rem;
    margin-bottom: 1rem;
    box-shadow: 0 4px 15px rgba(245, 158, 11, 0.1),
                inset 0 1px 0 rgba(255, 255, 255, 0.08);
    transition: all 0.3s ease;
}

.warn-box:hover {
    border-color: #fbbf24;
    box-shadow: 0 6px 20px rgba(245, 158, 11, 0.2),
                inset 0 1px 0 rgba(255, 255, 255, 0.1);
}

/* ── TEXTAREA ENHANCEMENTS ── */
textarea {
    font-family: 'JetBrains Mono', monospace !important;
    font-size: 0.85rem !important;
    border-radius: 10px !important;
    background-color: #0f1419 !important;
    border: 1.5px solid #334155 !important;
    color: #e2e8f0 !important;
    transition: all 0.3s ease !important;
}

textarea:focus {
    border-color: #6366f1 !important;
    box-shadow: 0 0 20px rgba(99, 102, 241, 0.3) !important;
}

/* ── BUTTON ENHANCEMENTS ── */
.stButton > button {
    border-radius: 12px !important;
    font-weight: 700 !important;
    font-size: 1.05rem !important;
    letter-spacing: 0.6px !important;
    transition: all 0.4s cubic-bezier(0.34, 1.56, 0.64, 1) !important;
    box-shadow: 0 5px 20px rgba(99, 102, 241, 0.25) !important;
    position: relative !important;
    overflow: hidden !important;
    border: 1px solid rgba(99, 102, 241, 0.4) !important;
    background: linear-gradient(135deg, rgba(99, 102, 241, 0.8) 0%, rgba(167, 139, 250, 0.6) 100%) !important;
}

.stButton > button::before {
    content: '';
    position: absolute;
    top: 0;
    left: -100%;
    width: 100%;
    height: 100%;
    background: linear-gradient(90deg, transparent, rgba(255, 255, 255, 0.2), transparent);
    transition: left 0.5s;
}

.stButton > button:hover {
    transform: translateY(-4px) scale(1.02) !important;
    box-shadow: 0 12px 35px rgba(99, 102, 241, 0.4), 0 0 20px rgba(99, 102, 241, 0.2) !important;
    border-color: rgba(167, 139, 250, 0.8) !important;
}

.stButton > button:hover::before {
    left: 100%;
}

.stButton > button:active {
    transform: translateY(-1px) scale(0.98) !important;
}

/* ── DATAFRAME STYLING ── */
.stDataFrame { 
    border-radius: 12px; 
    overflow: hidden;
    box-shadow: 0 4px 15px rgba(0, 0, 0, 0.2);
}

.stDataFrame [data-testid="stDataFrameContainer"] {
    background: linear-gradient(135deg, rgba(30, 41, 59, 0.8) 0%, rgba(15, 23, 42, 0.8) 100%);
}

/* ── EXPANDER STYLING ── */
.streamlit-expanderHeader {
    background: linear-gradient(90deg, #1e293b 0%, #0f172a 100%) !important;
    border-radius: 10px !important;
    border: 1px solid #334155 !important;
    transition: all 0.3s ease !important;
}

.streamlit-expanderHeader:hover {
    border-color: #6366f1 !important;
    background: linear-gradient(90deg, #312e81 0%, #1e2a4f 100%) !important;
}

/* ── FOOTER STYLING ── */
.footer {
    text-align: center;
    background: linear-gradient(90deg, rgba(99, 102, 241, 0.05) 0%, rgba(236, 72, 153, 0.05) 100%);
    color: #64748b;
    font-size: 0.85rem;
    padding: 2.5rem 0 1.5rem 0;
    border-top: 1.5px solid #334155;
    margin-top: 3rem;
    border-radius: 8px;
    font-weight: 500;
}

/* ── GLOBAL SMOOTH TRANSITIONS ── */
* {
    transition: background-color 0.3s ease, border-color 0.3s ease, color 0.3s ease !important;
}

/* side-by-side comparison styling */
.side-by-side {
    display: flex;
    gap: 1rem;
}
.side-by-side > div {
    flex: 1;
}

/* scrollable box used for both original and redacted text */
.scroll-box {
    max-height: 32rem;
    overflow-y: auto;
    background: #0f1419;
    color: #e2e8f0;
    padding: 0.4rem;
    font-family: 'JetBrains Mono', monospace;
    border: 1px solid #334155;
    border-radius: 6px;
    white-space: pre-wrap;
    word-break: break-word;
}

/* maintain previous blackbar-preview style but reuse scroll-box dims */
.blackbar-preview {
    /* background and colors already set above via .scroll-box */
    background: #0f172a;
}

/* ── DARK THEME OVERRIDES ── */
.stApp { 
    background: linear-gradient(135deg, #0f172a 0%, #0a1929 50%, #0f172a 100%);
    background-attachment: fixed;
}

/* ── SMOOTH SCROLLING ── */
html {
    scroll-behavior: smooth;
}

/* ── BLACK BAR REDACTION STYLING ── */
.blackbar-preview {
    font-family: monospace;
    background: #0f172a;
    border: 1px solid #334155;
    border-radius: 8px;
    padding: 1rem;
    color: #e2e8f0;
    white-space: pre-wrap;
    word-break: break-word;
    line-height: 1.8;
    font-size: 0.85rem;
}

/* ── PROGRESS BAR STYLING ── */
.progress-container {
    width: 100%;
    height: 8px;
    background: #1e293b;
    border-radius: 10px;
    margin: 1rem 0;
    overflow: hidden;
    border: 1px solid #334155;
}

.progress-fill {
    height: 100%;
    background: linear-gradient(90deg, #6366f1 0%, #a78bfa 100%);
    border-radius: 10px;
    transition: width 0.4s ease;
    box-shadow: 0 0 10px rgba(99, 102, 241, 0.5);
    animation: pulse-glow 1.5s ease-in-out infinite;
}

@keyframes pulse-glow {
    0%, 100% { box-shadow: 0 0 10px rgba(99, 102, 241, 0.5); }
    50% { box-shadow: 0 0 20px rgba(99, 102, 241, 0.8); }
}

.progress-step {
    display: flex;
    align-items: center;
    margin: 0.8rem 0;
    font-size: 0.95rem;
}

.progress-step-icon {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    width: 28px;
    height: 28px;
    border-radius: 50%;
    margin-right: 0.8rem;
    font-weight: 700;
    font-size: 0.8rem;
    background: #312e81;
    color: #c7d2fe;
    border: 2px solid #6366f1;
}

.progress-step-icon.active {
    background: linear-gradient(135deg, #6366f1 0%, #a78bfa 100%);
    color: #fff;
    animation: step-pulse 0.6s ease;
}

@keyframes step-pulse {
    0% { transform: scale(0.8); opacity: 0; }
    50% { transform: scale(1.1); }
    100% { transform: scale(1); opacity: 1; }
}

.progress-step-icon.done {
    background: #22c55e;
    color: #fff;
    border-color: #22c55e;
}

.progress-step-text {
    color: #cbd5e1;
}

.progress-step-text.active {
    color: #a5f3fc;
    font-weight: 600;
}

/* ── FILE UPLOAD ENHANCEMENT ── */
.file-info-card {
    background: linear-gradient(135deg, #1e293b 0%, #0f172a 100%);
    border: 1.5px solid #334155;
    border-radius: 12px;
    padding: 1rem 1.2rem;
    margin: 1rem 0;
    display: flex;
    align-items: center;
    gap: 1rem;
    transition: all 0.3s ease;
}

.file-info-card:hover {
    border-color: #6366f1;
    box-shadow: 0 4px 15px rgba(99, 102, 241, 0.15);
}

.file-icon {
    font-size: 2rem;
    min-width: 40px;
    text-align: center;
}

.file-details {
    flex: 1;
}

.file-name {
    color: #e2e8f0;
    font-weight: 600;
    margin-bottom: 0.3rem;
    word-break: break-word;
}

.file-meta {
    color: #94a3b8;
    font-size: 0.85rem;
    display: flex;
    gap: 1rem;
}

.file-meta span {
    display: flex;
    align-items: center;
    gap: 0.3rem;
}

/* ── TOOLTIP STYLING ── */
.tooltip-wrapper {
    position: relative;
    display: inline-block;
    cursor: help;
    border-bottom: 1px dotted #6366f1;
}

.tooltip {
    visibility: hidden;
    background: linear-gradient(135deg, #312e81 0%, #1e2a4f 100%);
    color: #a5f3fc;
    text-align: center;
    padding: 0.6rem 0.8rem;
    border-radius: 8px;
    position: absolute;
    z-index: 1000;
    bottom: 125%;
    left: 50%;
    transform: translateX(-50%);
    white-space: nowrap;
    border: 1px solid #6366f1;
    font-size: 0.8rem;
    font-weight: 500;
    box-shadow: 0 4px 15px rgba(99, 102, 241, 0.3);
    transition: all 0.2s ease;
}

.tooltip::after {
    content: '';
    position: absolute;
    top: 100%;
    left: 50%;
    margin-left: -5px;
    border-width: 5px;
    border-style: solid;
    border-color: #312e81 transparent transparent transparent;
}

.tooltip-wrapper:hover .tooltip {
    visibility: visible;
    opacity: 1;
}

/* ── ENHANCED STAT CARD WITH TOOLTIP ── */
.stat-card-wrapper {
    position: relative;
}

.stat-card-info {
    position: absolute;
    top: -8px;
    right: 8px;
    width: 20px;
    height: 20px;
    background: #6366f1;
    color: #fff;
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 0.75rem;
    font-weight: 700;
    cursor: help;
    opacity: 0;
    transition: opacity 0.2s ease;
}

.stat-card:hover .stat-card-info {
    opacity: 1;
}

</style>
""", unsafe_allow_html=True)


# ── Header ────────────────────────────────────────────────────────────────────
st.markdown(f"""
<div class="main-header">
  <div style="display:flex; align-items:center; gap:1.5rem; position:relative; z-index:1;">
    <img src="data:image/png;base64,{LOGO_B64}"
         style="width:128px; height:128px; object-fit:contain; border-radius:12px;
                filter: drop-shadow(0 0 20px rgba(99,102,241,0.7));
                animation: bounce-smooth 2.5s ease-in-out infinite;" />
    <div>
      <h1 style="margin:0 0 0.4rem 0;">SafeShield AI</h1>
      <p>Advanced PII Detection &amp; Redaction | Protect sensitive data before cloud upload and LLM training</p>
    </div>
  </div>
</div>
""", unsafe_allow_html=True)

# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("### ⚙️ Settings")

    redaction_mode = st.radio(
        "Redaction Mode",
        options=["full", "partial", "tag", "blackbar"],
        format_func=lambda x: {
            "full":     "🔴 Full  →  [REDACTED]",
            "partial":  "🟡 Partial  →  98765*****",
            "tag":      "🔵 Tag  →  [PHONE]",
            "blackbar": "⬛ Black Bar  →  ██████",
        }[x],
        index=0,
    )

    st.markdown("---")
    st.markdown("### 🛡 Detection Engines")
    st.markdown(f"{'🔧' if True else '❌'} **Regex** (always on)")
    st.markdown(f"{'📡' if SPACY_AVAILABLE else '⚠️ Not installed'} **spaCy NER**")
    st.markdown(f"{'📄' if is_pdf_available() else '⚠️ Not installed'} **PyPDF2**")
    st.markdown(f"{'⚡' if is_ocr_available() else '⚠️ Not installed'} **Tesseract OCR**")

    st.markdown("---")
    st.markdown("### 📋 PII Types Detected")
    pii_types = [
        "Email", "Phone", "PAN", "Aadhaar",
        "Credit Card", "Passport", "Date of Birth",
        "IPv4 Address", "Vehicle Number", "IFSC Code",
        "URL", "Name*", "Organization*", "Location*",
    ]
    for t in pii_types:
        st.markdown(f"<span class='pii-tag'>{t}</span>", unsafe_allow_html=True)
    st.caption("*spaCy NER required")

    st.markdown("---")
    st.markdown("### ⚡ Quick Test")
    if st.button("Load Sample Text"):
        st.session_state["sample_loaded"] = True

    # indicate sample mode
    if st.session_state.get("sample_loaded"):
        st.markdown(
            '<div class="info-box">🚦 <strong>Sample data loaded</strong> – the text below is pre-populated with demo content. '
            'Click the button to run a <em>direct evaluation</em> or edit the text.</div>',
            unsafe_allow_html=True,
        )
        if st.button("🔁 Clear Sample"):
            st.session_state["sample_loaded"] = False

    st.markdown("---")
    # ── User info & logout ────────────────────────────────────────────────────
    st.markdown(f"""
<div style="background:rgba(99,102,241,0.06);border:1px solid rgba(99,102,241,0.15);
border-radius:12px;padding:0.8rem 1rem;margin-bottom:0.5rem;">
  <div style="font-size:0.68rem;color:#475569;letter-spacing:1.5px;text-transform:uppercase;margin-bottom:0.3rem;">Signed in as</div>
  <div style="font-size:0.9rem;font-weight:600;color:#818cf8;">👤 {st.session_state.get('current_user','user')}</div>
</div>""", unsafe_allow_html=True)
    if st.button("🚪  Logout", use_container_width=True, key="_logout_btn"):
        st.session_state["authenticated"] = False
        st.session_state["current_user"]  = ""
        st.session_state["login_attempts"] = 0
        st.rerun()


# ── Sample text ───────────────────────────────────────────────────────────────
SAMPLE_TEXT = """━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
                    PROFESSIONAL RESUME - JOHN DOE
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

👤 PERSONAL INFORMATION
────────────────────────────────────────────────────────────────────
Full Name:          John Michael Doe
Username:           johndoe
Email:              john.doe@corporatemail.com
Personal Email:     johndoe93@gmail.com
Phone (Work):       +1-555-123-4567
Phone (Mobile):     +1-555-987-6543
Date of Birth:      March 15, 1993
SSN:                123-45-6789
Driver License:     DL-98765432

🏡 ADDRESS INFORMATION
────────────────────────────────────────────────────────────────────
Current Address:    567 Silicon Valley Boulevard, San Francisco, CA 94105
Permanent Address:  123 Main Street, New York, NY 10001
City:               San Francisco
State:              California
ZIP Code:           94105

💼 PROFESSIONAL CREDENTIALS
────────────────────────────────────────────────────────────────────
Passport Number:    A87654321
Passport Expiry:    12/31/2028
PAN (India):        AAAPD1234K
Aadhaar (India):    1234 5678 9012
Employee ID:        EMP-2024-98765

💰 FINANCIAL INFORMATION
────────────────────────────────────────────────────────────────────
Bank Account:       9876543210123456
Bank IFSC Code:     HDFC0001234
Credit Card 1:      4532 1488 0343 6467 (Exp: 12/26)
Credit Card 2:      5425 2334 3010 9903 (Exp: 08/25)
Debit Card:         6011 1234 5678 9123 (Exp: 05/27)
Routing Number:     021000021

🌐 ONLINE PRESENCE
────────────────────────────────────────────────────────────────────
LinkedIn:           https://linkedin.com/in/johndoe
GitHub:             https://github.com/johndoe
Twitter:            @johndoe_dev
Portfolio:          https://johndoe-portfolio.dev
Twitter Handle:     @johndoe_93

💻 EMERGENCY CONTACTS
────────────────────────────────────────────────────────────────────
Emergency Contact 1: Jane Doe
Relationship:       Spouse
Phone:              +1-555-111-2222
Email:              jane.doe@gmail.com

Emergency Contact 2: Robert John Doe (Senior)
Relationship:       Father
Phone:              +1-555-333-4444
Address:            789 Park Avenue, Chicago, IL 60601

🔒 SYSTEM & TECHNICAL INFO
────────────────────────────────────────────────────────────────────
Work IP Address:    192.168.1.105
VPN IP Accessed:    10.250.31.91
Device MAC:         00:1A:2B:3C:4D:5E
Company Domain:     johndoe@company.com
Office Location:    Building A, Floor 4, Desk 412

📝 ADDITIONAL NOTES
────────────────────────────────────────────────────────────────────
Manager: Sarah Smith (sarah.smith@company.com)
Department: Engineering
Start Date: 01/15/2018
Employee Type: Full-time Permanent
Salary Range: $120k - $150k annually
Last Review: Q4 2024

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"""

# ── Input Tabs ────────────────────────────────────────────────────────────────
tab_upload, tab_paste = st.tabs(["📁 Upload File", "✏️ Paste Text"])

raw_text   = ""
file_name  = "pasted_text.txt"
is_image_file = False  # track if upload was an image
extract_method = "Direct Input"

with tab_upload:
    st.markdown('<div class="section-title">Upload Document</div>', unsafe_allow_html=True)

    uploaded = st.file_uploader(
        "Supported formats: TXT, PDF, JPG, PNG",
        type=["txt", "pdf", "jpg", "jpeg", "png", "bmp"],
        label_visibility="collapsed",
    )

    if uploaded:
        file_name = uploaded.name
        file_size = uploaded.size
        
        # Display enhanced file info
        file_icon = get_file_icon(file_name)
        st.markdown(f"""
        <div class="file-info-card">
            <div class="file-icon">{file_icon}</div>
            <div class="file-details">
                <div class="file-name">{file_name}</div>
                <div class="file-meta">
                    <span>📏 {format_file_size(file_size)}</span>
                    <span>🚀 Ready to process</span>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        # Track whether this is an image upload
        _img_exts = {"jpg", "jpeg", "png", "bmp"}
        is_image_file = file_name.rsplit(".", 1)[-1].lower() in _img_exts

        with st.spinner(f"Extracting text from **{file_name}**…"):
            try:
                raw_text, extract_method = extract_text(uploaded)
                st.markdown(
                    f'<div class="info-box">💾 Text extracted via <strong>{extract_method}</strong> '
                    f'— <strong>{len(raw_text):,}</strong> characters</div>',
                    unsafe_allow_html=True,
                )
            except RuntimeError as e:
                st.markdown(f'<div class="warn-box">⚠️ {e}</div>', unsafe_allow_html=True)
            except Exception as e:
                st.error(f"Error: {e}")

with tab_paste:
    st.markdown('<div class="section-title">Paste or type text</div>', unsafe_allow_html=True)

    default_val = SAMPLE_TEXT if st.session_state.get("sample_loaded") else ""
    pasted = st.text_area(
        "Text input",
        value=default_val,
        height=220,
        placeholder="Paste any document content here…",
        label_visibility="collapsed",
    )
    if pasted.strip():
        raw_text      = pasted
        file_name     = "pasted_text.txt"
        extract_method = "Direct Input"

# ── Analyse Button ────────────────────────────────────────────────────────────
st.markdown("<br>", unsafe_allow_html=True)
run_label = "🔍  Detect & Redact PII"
if st.session_state.get("sample_loaded"):
    run_label = "🔍  Redact Sample Text"
run = st.button(run_label, type="primary", use_container_width=True)

if run:
    if not raw_text.strip():
        st.warning("⚠️ Please upload a file or paste some text first.")
        st.stop()

    # ── Detection ─────────────────────────────────────────────────────────────
    # Show progress tracking
    display_progress_steps()
    
    with st.spinner("Running PII detection…"):
        pii_list   = detect_all_pii(raw_text)
        risk_level = calculate_risk(pii_list)
        redacted   = redact_text(raw_text, pii_list, mode=redaction_mode)
        report     = generate_report(file_name, pii_list, risk_level, redaction_mode)
        report_json = report_to_json(report)
        accuracy   = get_accuracy_summary(pii_list)

    # ── Stat Cards ────────────────────────────────────────────────────────────
    st.markdown("<br>", unsafe_allow_html=True)
    c1, c2, c3, c4 = st.columns(4)
    risk_color = RISK_COLORS[risk_level]

    with c1:
        st.markdown(f"""
        <div class="stat-card-wrapper">
            <div class="stat-card">
              <div class="number">{len(pii_list)}</div>
              <div class="label">PII Items Found</div>
              <div class="stat-card-info" title="Total number of PII items detected">?</div>
            </div>
        </div>""", unsafe_allow_html=True)

    with c2:
        unique_types = len(set(p["type"] for p in pii_list))
        st.markdown(f"""
        <div class="stat-card-wrapper">
            <div class="stat-card">
              <div class="number">{unique_types}</div>
              <div class="label">Unique PII Types</div>
              <div class="stat-card-info" title="Number of different PII categories">?</div>
            </div>
        </div>""", unsafe_allow_html=True)

    with c3:
        st.markdown(f"""
        <div class="stat-card-wrapper">
            <div class="stat-card">
              <div class="number" style="color:#22c55e">{accuracy['regex_percentage']}%</div>
              <div class="label">Regex Detections</div>
              <div class="stat-card-info" title="Pattern-based detection accuracy">?</div>
            </div>
        </div>""", unsafe_allow_html=True)

    with c4:
        risk_icons  = {"Low": "🟢", "Medium": "🟡", "High": "🔴"}
        risk_bg     = {"Low": "rgba(34,197,94,0.15)",  "Medium": "rgba(245,158,11,0.15)",  "High": "rgba(239,68,68,0.15)"}
        risk_border = {"Low": "rgba(34,197,94,0.4)",   "Medium": "rgba(245,158,11,0.4)",   "High": "rgba(239,68,68,0.4)"}
        risk_descs  = {
            "Low":    "Minimal PII. Safe to process.",
            "Medium": "Moderate PII. Review before sharing.",
            "High":   "High PII. Requires immediate redaction.",
        }
        st.markdown(f"""
        <div class="stat-card-wrapper">
            <div class="stat-card" style="border-color:{risk_border[risk_level]};background:linear-gradient(135deg,{risk_bg[risk_level]},#0f172a);">
              <div style="font-size:2.2rem;line-height:1;margin-bottom:0.2rem;">{risk_icons[risk_level]}</div>
              <div style="font-size:1.6rem;font-weight:800;color:{risk_color};font-family:'JetBrains Mono',monospace;margin-bottom:0.2rem;">{risk_level.upper()}</div>
              <div style="color:#94a3b8;font-size:0.72rem;font-style:italic;margin-bottom:0.4rem;">{risk_descs[risk_level]}</div>
              <div class="label">Risk Level</div>
            </div>
        </div>""", unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # ── PII Table ─────────────────────────────────────────────────────────────
    if pii_list:
        st.markdown('<div class="section-title">🔎 Detected PII Items</div>', unsafe_allow_html=True)
        df = pd.DataFrame([
            {"#": i+1, "Type": p["type"], "Value": p["value"], "Source": p["source"].upper()}
            for i, p in enumerate(pii_list)
        ])

        # Color-code source column
        def highlight_source(val):
            if val == "REGEX":
                return "background-color: #1e3a5f; color: #93c5fd"
            return "background-color: #1a2e1a; color: #86efac"

        st.dataframe(
            df.style.applymap(highlight_source, subset=["Source"]),
            use_container_width=True,
            hide_index=True,
            height=min(400, 50 + len(df) * 38),
        )
    else:
        st.success("🎉 No PII detected in the provided text.")

    # ── Side-by-side comparison ───────────────────────────────────────────────
    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown('<div class="section-title">📄 Original vs Redacted</div>', unsafe_allow_html=True)

    # ensure consistent sizing using wrapper class
    st.markdown('<div class="side-by-side">', unsafe_allow_html=True)
    col_orig, col_red = st.columns([1,1])
    with col_orig:
        st.caption("🔓 Original Text")
        st.markdown(
            f'<div class="scroll-box">{raw_text.replace(chr(10), "<br>")}</div>',
            unsafe_allow_html=True,
        )
    with col_red:
        if redaction_mode == "blackbar":
            st.caption("⬛ Redacted Text (Black Bar Mode)")
            st.markdown(
                f'<div class="scroll-box blackbar-preview">{redacted.replace(chr(10), "<br>").replace(" ", "&nbsp;")}</div>',
                unsafe_allow_html=True
            )
        else:
            st.caption("🔒 Redacted Text")
            st.markdown(
                f'<div class="scroll-box">{redacted.replace(chr(10), "<br>")}</div>',
                unsafe_allow_html=True,
            )
    # close side-by-side wrapper
    st.markdown('</div>', unsafe_allow_html=True)

    # ── Image redaction (only for image uploads) ──────────────────────────────
    if is_image_file and pii_list:
        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown('<div class="section-title">🖼️ Image Redaction</div>', unsafe_allow_html=True)
        uploaded.seek(0)
        orig_img     = Image.open(uploaded).convert("RGB")
        redacted_img = redact_image(orig_img, pii_list)
        ic1, ic2 = st.columns(2)
        with ic1:
            st.caption("🔓 Original Image")
            st.image(orig_img, use_container_width=True)
        with ic2:
            st.caption("🔒 Redacted Image")
            st.image(redacted_img, use_container_width=True)
        _img_ext  = file_name.rsplit(".", 1)[-1].lower()
        _img_fmt  = "PNG" if _img_ext == "png" else "JPEG"
        _img_mime = "image/png" if _img_ext == "png" else "image/jpeg"
        st.download_button(
            label="🖼️ Download Redacted Image",
            data=image_to_bytes(redacted_img, _img_fmt),
            file_name=f"{file_name.rsplit('.', 1)[0]}_redacted.{_img_ext}",
            mime=_img_mime,
            use_container_width=True,
        )
    elif is_image_file:
        st.markdown("<br>", unsafe_allow_html=True)
        st.info("No PII detected — image redaction not needed.")

    # ── Downloads ─────────────────────────────────────────────────────────────
    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown('<div class="section-title">⬇️ Downloads</div>', unsafe_allow_html=True)

    dl1, dl2, dl3 = st.columns([1,1,1])
    base_name = file_name.rsplit(".", 1)[0]

    with dl1:
        st.download_button(
            label="📄 Download Redacted File (TXT)",
            data=redacted.encode("utf-8"),
            file_name=f"{base_name}_redacted.txt",
            mime="text/plain",
            use_container_width=True,
        )
    with dl2:
        st.download_button(
            label="📄 Download Redacted File (PDF)",
            data=generate_pdf_bytes(redacted),
            file_name=f"{base_name}_redacted.pdf",
            mime="application/pdf",
            use_container_width=True,
        )
    with dl3:
        st.download_button(
            label="📊 Download Redaction Report (JSON)",
            data=report_json,
            file_name=f"{base_name}_report.json",
            mime="application/json",
            use_container_width=True,
        )

    # ── Report Preview ────────────────────────────────────────────────────────
    with st.expander("👁 Preview Redaction Report JSON"):
        st.code(report_json, language="json")

    # ── Type Breakdown Chart ──────────────────────────────────────────────────
    if pii_list:
        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown('<div class="section-title">📊 PII Type Breakdown</div>', unsafe_allow_html=True)
        type_counts = report["pii_type_breakdown"]
        chart_df = pd.DataFrame(
            {"PII Type": list(type_counts.keys()), "Count": list(type_counts.values())}
        ).sort_values("Count", ascending=False)
        st.bar_chart(chart_df.set_index("PII Type"), use_container_width=True, height=280)

    # ── Compliance Footer ─────────────────────────────────────────────────────
    st.markdown("<br>", unsafe_allow_html=True)
    with st.expander("📜 Privacy Compliance Notes"):
        for note in report["compliance_notes"]:
            st.markdown(f"- {note}")

# ── Footer ────────────────────────────────────────────────────────────────────
st.markdown("""
<div class="footer">
  SafeShield AI v1.0 &nbsp;|&nbsp; Enterprise-Grade PII Protection &nbsp;|&nbsp;
  GDPR · HIPAA · India DPDP Act 2023 Compliant
</div>
""", unsafe_allow_html=True)
