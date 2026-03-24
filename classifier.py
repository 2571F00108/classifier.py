"""
UC-0A: Complaint Classifier
NASSCOM AI Code Sarathi — Vibe Coding Workshop

Reads a CSV of civic complaints and classifies each by:
  - category  : Roads / Water / Sanitation / Electricity / Public Safety / Other
  - severity  : LOW / MEDIUM / HIGH / CRITICAL
  - reasoning : one-sentence explanation

Usage:
    python classifier.py --input ../../data/city-test-files/test_pune.csv --output results_pune.csv

    Replace 'pune' with your city name as needed.
"""

import csv
import argparse
import sys
from pathlib import Path


# ---------------------------------------------------------------------------
# Keyword maps — order matters: first match wins for category
# ---------------------------------------------------------------------------
CATEGORY_KEYWORDS = {
    "Roads": [
        "pothole", "road", "footpath", "pavement", "tar", "divider",
        "speed breaker", "kerb", "asphalt", "bitumen", "median",
    ],
    "Water": [
        "water", "pipe", "supply", "pressure", "borewell", "tanker",
        "leakage", "tap", "drinking", "sewage pipe", "water board",
    ],
    "Sanitation": [
        "garbage", "waste", "drain", "sewage", "smell", "dustbin",
        "sweeper", "trash", "litter", "filth", "stench", "dump",
        "open drain", "blocked drain",
    ],
    "Electricity": [
        "power", "electricity", "light", "streetlight", "street light",
        "transformer", "wire", "voltage", "outage", "blackout", "electric",
        "bulb", "pole",
    ],
    "Public Safety": [
        "dog", "stray", "manhole", "open manhole", "unsafe", "collapse",
        "wall", "building", "structure", "broken", "dangerous", "hazard",
        "accident prone",
    ],
}

CRITICAL_TRIGGERS = [
    "fire", "flood", "collapse", "explosion", "gas leak", "blast",
    "building fell", "wall fell", "roof fell",
]

HIGH_TRIGGERS = [
    "injury", "injured", "hurt", "accident", "bleeding", "blood",
    "child", "children", "school", "hospital", "clinic",
    "third time", "fourth time", "weeks ago", "months ago",
    "many weeks", "several weeks", "many months", "several months",
    "still not", "again and again", "repeated", "multiple times",
]

LOW_TRIGGERS = [
    "paint", "colour", "color", "aesthetic", "looks bad", "ugly",
    "minor noise", "slight noise",
]


# ---------------------------------------------------------------------------
# Core classification logic
# ---------------------------------------------------------------------------

def classify_complaint(text: str) -> dict:
    """
    Classify a single complaint text.
    Returns a dict with keys: category, severity, reasoning.
    """
    if not text or not text.strip():
        return {
            "category": "Other",
            "severity": "MEDIUM",
            "reasoning": "Empty complaint text; defaulting to Other / MEDIUM.",
        }

    lower = text.lower()

    # --- Determine category ---
    category = "Other"
    for cat, keywords in CATEGORY_KEYWORDS.items():
        if any(kw in lower for kw in keywords):
            category = cat
            break

    # --- Determine severity ---
    if any(t in lower for t in CRITICAL_TRIGGERS):
        severity = "CRITICAL"
        trigger_type = "emergency trigger (fire/flood/collapse)"
    elif any(t in lower for t in HIGH_TRIGGERS):
        severity = "HIGH"
        trigger_type = "high-risk trigger (injury/child/hospital/repeated)"
    elif any(t in lower for t in LOW_TRIGGERS):
        severity = "LOW"
        trigger_type = "cosmetic/minor issue"
    else:
        severity = "MEDIUM"
        trigger_type = "standard complaint with no escalation triggers"

    reasoning = (
        f"Classified as {category} based on complaint keywords; "
        f"severity set to {severity} due to {trigger_type}."
    )

    return {
        "category": category,
        "severity": severity,
        "reasoning": reasoning,
    }


# ---------------------------------------------------------------------------
# CSV processing
# ---------------------------------------------------------------------------

def process_csv(input_path: str, output_path: str) -> None:
    """
    Read input CSV, classify each complaint, write enriched output CSV.
    """
    input_file = Path(input_path)
    if not input_file.exists():
        print(f"[ERROR] Input file not found: {input_path}", file=sys.stderr)
        sys.exit(1)

    rows_out = []
    severity_counts = {"LOW": 0, "MEDIUM": 0, "HIGH": 0, "CRITICAL": 0}

    with open(input_file, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        fieldnames = reader.fieldnames or []

        # Try to find the complaint text column (flexible naming)
        text_col = None
        for candidate in ["complaint_text", "complaint", "description", "text", "details"]:
            if candidate in fieldnames:
                text_col = candidate
                break

        if text_col is None:
            # Fall back to the last column
            text_col = fieldnames[-1] if fieldnames else None

        if text_col is None:
            print("[ERROR] Could not find a complaint text column in the CSV.", file=sys.stderr)
            sys.exit(1)

        print(f"[INFO] Using column '{text_col}' as complaint text.")

        for row in reader:
            complaint_text = row.get(text_col, "")
            result = classify_complaint(complaint_text)
            row["category"] = result["category"]
            row["severity"] = result["severity"]
            row["reasoning"] = result["reasoning"]
            severity_counts[result["severity"]] += 1
            rows_out.append(row)

    out_fieldnames = list(fieldnames) + ["category", "severity", "reasoning"]

    with open(output_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=out_fieldnames)
        writer.writeheader()
        writer.writerows(rows_out)

    # Summary
    total = len(rows_out)
    print(f"\n[DONE] Processed {total} complaint(s) → {output_path}")
    print(f"  CRITICAL : {severity_counts['CRITICAL']}")
    print(f"  HIGH     : {severity_counts['HIGH']}")
    print(f"  MEDIUM   : {severity_counts['MEDIUM']}")
    print(f"  LOW      : {severity_counts['LOW']}")


# ---------------------------------------------------------------------------
# CLI entry point
# ---------------------------------------------------------------------------

def main():
    parser = argparse.ArgumentParser(
        description="UC-0A: Civic Complaint Classifier"
    )
    parser.add_argument(
        "--input", "-i",
        required=True,
        help="Path to input CSV (e.g., ../../data/city-test-files/test_pune.csv)",
    )
    parser.add_argument(
        "--output", "-o",
        required=True,
        help="Path for output CSV (e.g., results_pune.csv)",
    )
    args = parser.parse_args()
    process_csv(args.input, args.output)


if __name__ == "__main__":
    main()
