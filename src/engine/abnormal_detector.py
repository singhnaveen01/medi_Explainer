"""Detect abnormal medical values from report text"""

import re
from typing import List, Dict
from src.engine.languages import MEDICAL_RANGES


def detect_abnormal_values(text: str) -> List[Dict]:
    findings   = []
    text_lower = text.lower()
    for param, ranges in MEDICAL_RANGES.items():
        pattern = rf"{re.escape(param)}[\s:=]+([0-9]+\.?[0-9]*)"
        for match in re.finditer(pattern, text_lower):
            try:
                value    = float(match.group(1))
                status   = "NORMAL"
                severity = "green"
                if value < ranges["min"]:
                    status   = "LOW"
                    severity = "red" if (ranges["min"] - value) / ranges["min"] > 0.2 else "yellow"
                elif value > ranges["max"]:
                    status   = "HIGH"
                    severity = "red" if (value - ranges["max"]) / ranges["max"] > 0.2 else "yellow"
                findings.append({
                    "parameter":    param.upper(),
                    "value":        value,
                    "unit":         ranges["unit"],
                    "normal_range": f"{ranges['min']} – {ranges['max']}",
                    "status":       status,
                    "severity":     severity,
                })
            except Exception:
                continue
    return findings
