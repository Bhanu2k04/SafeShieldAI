#!/usr/bin/env python3
"""
run_patch.py
Drop into SafeShield_AI/ folder and run:  python run_patch.py

Fixes:
  1. UnicodeEncodeError crash on PDF download
  2. Adds SafeShield AI logo to the header
"""
import re, sys, os

APP = "app.py"
if not os.path.exists(APP):
    print("ERROR: run this from inside SafeShield_AI/")
    sys.exit(1)

content = open(APP, encoding="utf-8").read()
backup  = content[:]

# ─────────────────────────────────────────────────────────────────────────────
# FIX 1 — Replace the broken generate_pdf_bytes with a Unicode-safe version
# ─────────────────────────────────────────────────────────────────────────────

FIXED_PDF_FUNC = (
    'def generate_pdf_bytes(text: str) -> bytes:\n'
    '    """Unicode-safe PDF generator. Replaces non-latin-1 chars to avoid crash."""\n'
    '    safe_lines = []\n'
    '    newline = chr(10)\n'
    '    for line in text.split(newline):\n'
    '        safe_line = ""\n'
    '        for ch in line:\n'
    '            try:\n'
    '                ch.encode("latin-1")\n'
    '                safe_line += ch\n'
    '            except UnicodeEncodeError:\n'
    '                safe_line += "?"\n'
    '        safe_lines.append(safe_line)\n'
    '    pdf = FPDF()\n'
    '    pdf.set_auto_page_break(auto=True, margin=15)\n'
    '    pdf.add_page()\n'
    '    pdf.set_font("Courier", size=10)\n'
    '    for line in safe_lines:\n'
    '        try:\n'
    '            pdf.multi_cell(0, 5, line)\n'
    '        except Exception:\n'
    '            pdf.multi_cell(0, 5, "[encoding error]")\n'
    '    raw = pdf.output(dest="S")\n'
    '    if isinstance(raw, str):\n'
    '        return raw.encode("latin-1")\n'
    '    return bytes(raw)'
)

# Find the function using line-by-line search (most reliable)
lines = content.splitlines(keepends=True)
start_idx = None
end_idx   = None

for i, line in enumerate(lines):
    if 'def generate_pdf_bytes' in line:
        start_idx = i
    if start_idx is not None and 'return pdf.output(dest="S")' in line:
        end_idx = i
        break

if start_idx is not None and end_idx is not None:
    lines[start_idx : end_idx + 1] = [FIXED_PDF_FUNC + '\n']
    content = ''.join(lines)
    print("OK  [Fix 1] generate_pdf_bytes replaced — PDF will no longer crash")
else:
    print("WARN [Fix 1] generate_pdf_bytes not found — check app.py manually")

# ─────────────────────────────────────────────────────────────────────────────
# FIX 2 — Add logo to header (only if safeshield_logo_b64.txt exists)
# ─────────────────────────────────────────────────────────────────────────────

logo_file = "safeshield_logo_b64.txt"
if os.path.exists(logo_file):
    LOGO_B64 = open(logo_file, encoding="utf-8").read().strip()

    # Step 2a: inject constant after imports
    ANCHOR = "from modules.report_generator import generate_report, report_to_json, get_accuracy_summary"
    if "LOGO_B64" not in content and ANCHOR in content:
        content = content.replace(ANCHOR, ANCHOR + '\nLOGO_B64 = "' + LOGO_B64 + '"\n')
        print("OK  [Fix 2a] LOGO_B64 constant added")
    else:
        print("SKIP [Fix 2a] LOGO_B64 already present or anchor not found")

    # Step 2b: replace header block
    lines = content.splitlines(keepends=True)
    hdr_start = None
    hdr_end   = None
    for i, line in enumerate(lines):
        if 'class="main-header"' in line or "class=\\'main-header\\'" in line:
            # walk back to find the st.markdown call
            for j in range(max(0, i-3), i+1):
                if 'st.markdown' in lines[j]:
                    hdr_start = j
                    break
        if hdr_start is not None and 'unsafe_allow_html=True' in line:
            hdr_end = i
            break

    if hdr_start is not None and hdr_end is not None:
        NEW_HEADER_LINES = [
            'st.markdown(f"""\n',
            '<div class="main-header">\n',
            '  <div style="display:flex; align-items:center; gap:1.5rem; position:relative; z-index:1;">\n',
            '    <img src="data:image/png;base64,{LOGO_B64}"\n',
            '         style="width:88px; height:88px; object-fit:contain; border-radius:12px;\n',
            '                filter: drop-shadow(0 0 20px rgba(99,102,241,0.7));\n',
            '                animation: bounce-smooth 2.5s ease-in-out infinite;" />\n',
            '    <div>\n',
            '      <h1 style="margin:0 0 0.4rem 0;">SafeShield AI</h1>\n',
            '      <p>Advanced PII Detection &amp; Redaction | Protect sensitive data before cloud upload and LLM training</p>\n',
            '    </div>\n',
            '  </div>\n',
            '</div>\n',
            '""", unsafe_allow_html=True)\n',
        ]
        lines[hdr_start : hdr_end + 1] = NEW_HEADER_LINES
        content = ''.join(lines)
        print("OK  [Fix 2b] Header updated with logo")
    else:
        print("WARN [Fix 2b] Header block not found — logo not added (PDF fix still applied)")
else:
    print("INFO [Fix 2] No safeshield_logo_b64.txt found — skipping logo")
    print("     (put the file in SafeShield_AI/ and re-run to add the logo)")

# ─────────────────────────────────────────────────────────────────────────────
# SAVE
# ─────────────────────────────────────────────────────────────────────────────
open(APP + ".bak", "w", encoding="utf-8").write(backup)
open(APP, "w", encoding="utf-8").write(content)
print("\nSaved. Original backed up to app.py.bak")
print("Run:  python -m streamlit run app.py --browser.gatherUsageStats false")
