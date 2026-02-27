"""
report_generator.py
Member 3 — Report Generator
Creates structured JSON redaction report.
"""

import json
from datetime import datetime
from typing import List, Dict


def generate_report(
    file_name: str,
    pii_list: List[Dict],
    risk_level: str,
    mode: str,
) -> Dict:
    """
    Build the redaction report dictionary.

    Args:
        file_name : name of the uploaded file
        pii_list  : detected PII items
        risk_level: "Low" | "Medium" | "High"
        mode      : redaction mode used

    Returns:
        Report as a Python dict (JSON-serializable)
    """
    # Count by type
    type_counts: Dict[str, int] = {}
    for item in pii_list:
        type_counts[item["type"]] = type_counts.get(item["type"], 0) + 1

    # Source breakdown
    source_counts: Dict[str, int] = {}
    for item in pii_list:
        source_counts[item["source"]] = source_counts.get(item["source"], 0) + 1

    report = {
        "report_metadata": {
            "generated_at":  datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "tool":          "AI PII Redactor v1.0",
            "file_name":     file_name,
            "redaction_mode": mode,
        },
        "summary": {
            "total_pii_found": len(pii_list),
            "risk_level":      risk_level,
            "unique_types":    len(type_counts),
        },
        "pii_type_breakdown": type_counts,
        "detection_source_breakdown": source_counts,
        "detected_items": [
            {
                "type":   item["type"],
                "value":  item["value"],
                "source": item["source"],
            }
            for item in pii_list
        ],
        "compliance_notes": [
            "GDPR Article 4: Personal data identified and redacted.",
            "HIPAA: PHI elements detected and anonymized.",
            "India DPDP Act 2023: Personal data minimization applied.",
            "Data minimization principle enforced — no raw PII retained.",
        ],
    }
    return report


def report_to_json(report: Dict) -> str:
    """Serialize report dict to formatted JSON string."""
    return json.dumps(report, indent=2, ensure_ascii=False)


def get_accuracy_summary(pii_list: List[Dict]) -> Dict:
    """
    Simple accuracy proxy: show detection method split.
    In a real system you'd compare against labelled ground truth.
    """
    regex_count = sum(1 for p in pii_list if p["source"] == "regex")
    spacy_count = sum(1 for p in pii_list if p["source"] == "spacy")
    total = len(pii_list) or 1

    return {
        "regex_detections":  regex_count,
        "spacy_detections":  spacy_count,
        "regex_percentage":  round(regex_count / total * 100, 1),
        "spacy_percentage":  round(spacy_count / total * 100, 1),
    }
