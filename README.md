# 🔐 AI PII Redactor for Public Datasets

Detect and mask Personally Identifiable Information (PII) from text, PDFs, and images — before cloud upload or LLM training.

---

## 🚀 Quick Start (3 Steps)

```bash
# 1. Install Python dependencies
pip install -r requirements.txt

# 2. Download spaCy language model
python -m spacy download en_core_web_sm

# 3. Run the app
streamlit run app.py
```

App opens at: **http://localhost:8501**

---

### 📦 Download Options
Each redaction run exposes three download buttons in the UI:

- **Text (.txt)** – redacted version of the input.
- **PDF (.pdf)** – formatted PDF copy of the redacted text.
- **JSON (.json)** – detailed redaction report with PII breakdown.

The buttons appear under the **⬇️ Downloads** section after processing.


---

## 🖥 Tesseract OCR Setup (for image support)

### Windows
Download installer: https://github.com/UB-Mannheim/tesseract/wiki
Add to PATH: `C:\Program Files\Tesseract-OCR`

### macOS
```bash
brew install tesseract
```

### Linux/Ubuntu
```bash
sudo apt install tesseract-ocr
```

---

## 📁 Project Structure

```
AI-PII-Redactor/
├── app.py                      ← Streamlit UI (Member 3)
├── requirements.txt
├── modules/
│   ├── pii_detector.py         ← Regex + spaCy NER (Member 1)
│   ├── ocr_handler.py          ← PDF + OCR extraction (Member 2)
│   ├── redactor.py             ← Redaction logic + risk scoring (Member 3)
│   └── report_generator.py     ← JSON report generator (Member 3)
├── sample_data/
│   └── sample_resume.txt       ← Test with this file
└── outputs/                    ← Downloaded files appear here
```

---

## 🔍 PII Types Detected

| Category         | Examples                              | Engine     |
|------------------|---------------------------------------|------------|
| Email            | user@example.com                      | Regex      |
| Phone            | 9876543210, +91-9876543210            | Regex      |
| PAN              | ABCDE1234F                            | Regex      |
| Aadhaar          | 1234 5678 9012                        | Regex      |
| Credit Card      | 4111 1111 1111 1111                   | Regex      |
| Passport         | A1234567                              | Regex      |
| Date of Birth    | 15/08/1994                            | Regex      |
| Vehicle Number   | KA 01 AB 1234                         | Regex      |
| IFSC Code        | HDFC0001234                           | Regex      |
| IPv4 Address     | 192.168.1.1                           | Regex      |
| URL              | https://example.com                   | Regex      |
| Name             | Rahul Sharma                          | spaCy NER  |
| Organization     | Infosys Ltd.                          | spaCy NER  |
| Location         | Bengaluru, Karnataka                  | spaCy NER  |

---

## 🎯 Redaction Modes

| Mode    | Example Output        |
|---------|-----------------------|
| Full    | `[REDACTED]`          |
| Partial | `9876543210 → 9876*****` |
| Tag     | `[PHONE]`, `[EMAIL]`  |

---

## 📊 Risk Scoring

| PII Count | Risk Level |
|-----------|------------|
| 0–2       | 🟢 Low      |
| 3–5       | 🟡 Medium   |
| 6+        | 🔴 High     |
> Sensitive types (Aadhaar, PAN, Credit Card, Passport) boost risk level.

---

## 📄 Redaction Report (JSON)

```json
{
  "report_metadata": {
    "generated_at": "2025-01-15 14:32:10",
    "tool": "AI PII Redactor v1.0",
    "file_name": "resume.pdf",
    "redaction_mode": "full"
  },
  "summary": {
    "total_pii_found": 8,
    "risk_level": "High",
    "unique_types": 5
  },
  "pii_type_breakdown": {
    "Email": 2,
    "Phone": 2,
    "PAN": 1,
    "Aadhaar": 1,
    "Name": 2
  },
  "compliance_notes": ["GDPR", "HIPAA", "India DPDP Act 2023"]
}
```

---

## 📜 Privacy Compliance

- **GDPR** — Article 4: Personal data identified and redacted
- **HIPAA** — PHI elements anonymized
- **India DPDP Act 2023** — Data minimization applied
- **Data Minimization Principle** — No raw PII retained after redaction

---

## 👥 Team Work Division

| Member   | Module                              |
|----------|-------------------------------------|
| Member 1 | `modules/pii_detector.py`           |
| Member 2 | `modules/ocr_handler.py`            |
| Member 3 | `modules/redactor.py` + `modules/report_generator.py` + `app.py` |

---

## 🎤 Hackathon Demo Flow

1. Open app at `localhost:8501`
2. Click **"Load Sample Text"** in sidebar
3. Click **"Detect & Redact PII"**
4. Show detected PII table → risk score → redacted output
5. Download redacted file + JSON report
6. Switch to Partial/Tag mode to show flexibility
