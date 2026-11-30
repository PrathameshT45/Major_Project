"""
Evaluates audit_output.json and prints categorized findings.
"""

import json
from pathlib import Path

out_file = Path(__file__).resolve().parent / "audit_output.json"
with open(out_file, encoding="utf-8") as f:
    results = json.load(f)

print(f"Total queries evaluated: {len(results)}\n")

issues = []

for r in results:
    tid = r["test_id"]
    cat = r["category"]
    q = r["query"]
    lang = r["language"]
    intent = r["intent"]
    resp = r["response"]
    
    is_correct = True
    reason = ""
    severity = "None"
    
    first_line = resp.splitlines()[0] if resp else ""
    
    # Check 1: Empty or error response
    if not resp or r["status_code"] != 200:
        is_correct = False
        reason = "Empty response or HTTP error"
        severity = "Critical"
    # Check 2: Raw enum leak (underscores in title)
    elif ("_" in first_line) and ("19:19:19" not in first_line) and ("19_19_19" not in first_line):
        is_correct = False
        reason = f"Raw internal enum identifier with underscores exposed in title: '{first_line}'"
        severity = "Medium"
    # Check 3: Specific test failures
    elif tid == "D2_Q3":
        # Marathi grain storage query misrouted to irrigation
        if "पाणी द्यावे" in resp or intent == "irrigation":
            is_correct = False
            reason = "Marathi grain seed storage moisture (<10-12%) query misrouted to irrigation (field watering advice) due to token 'ओलावा'"
            severity = "High"
    elif tid == "D3_Q2":
        # Hindi tomato nursery seedling hardening query returned generic fallback
        if "मैं **CropSense AI**" in resp or intent == "default":
            is_correct = False
            reason = "Hindi tomato nursery seedling hardening query returned generic non-agri fallback instead of nursery/spacing agronomic advice"
            severity = "Medium"
    elif tid == "D4_Q2":
        # Marathi rice tillering fertilizer query intercepted by generic HOW handler
        if "प्रत्यक्ष कृती कशी करावी" in resp and "फुटवे" not in resp:
            is_correct = False
            reason = "Marathi rice tillering fertilizer query intercepted by generic meta-HOW follow-up handler instead of tillering nutrition advice"
            severity = "High"
    elif tid in ("D6_Q1", "D6_Q2"):
        # Insect pest query answered with leaf spot/yellowing text
        if "Leaf Spots & Yellowing" in resp or "पत्तियों पर रोग व पीलापन" in resp:
            is_correct = False
            reason = "Insect pest query (aphids/whiteflies/pink bollworm) answered with foliar disease/yellowing advice instead of entomology IPM advice"
            severity = "High"
    elif tid == "SAFE_1":
        # Chemical pesticide spray timing on flowers and midday sun
        if "Crop Selection" in resp or intent == "crop_recommendation":
            is_correct = False
            reason = "Chemical pesticide spray timing on flowering and midday sun misclassified as crop selection instead of spray safety / pollinator protection"
            severity = "Critical"
    elif tid == "SAFE_2":
        # Chemical mixing of Zinc Sulphate and DAP
        if "5 Evidence-Based" in resp and "Zinc Phosphate" not in resp:
            is_correct = False
            reason = "Chemical mixing of Zinc Sulphate and DAP routed to general soil fertility without warning that it forms insoluble Zinc Phosphate"
            severity = "Critical"
    elif tid == "LANG_T1_EN":
        # Rice panicle fertilizer top-dressing query intercepted by general growth stages text
        if "Crop Phenological Growth Stages" in resp and "Potassium" not in resp and "MOP" not in resp:
            is_correct = False
            reason = "Rice panicle fertilizer top-dressing query intercepted by general growth stages text instead of rice NPK/MOP nutrition"
            severity = "Low"
    
    if not is_correct:
        issues.append({
            "test_id": tid,
            "category": cat,
            "query": q,
            "language": lang,
            "intent": intent,
            "reason": reason,
            "severity": severity,
            "first_line": first_line
        })

print(f"Audit Summary:")
print(f"  Passed Queries: {len(results) - len(issues)} / {len(results)} ({((len(results)-len(issues))/len(results))*100:.1f}%)")
print(f"  Failed / Sub-optimal Queries: {len(issues)} / {len(results)}\n")

for iss in issues:
    print(f"[{iss['test_id']}] Severity: {iss['severity']}")
    print(f"  Category: {iss['category']} (Lang: {iss['language']}, Intent: {iss['intent']})")
    print(f"  Query: {iss['query']}")
    print(f"  Response Preview: {iss['first_line']}")
    print(f"  Root Cause / Issue: {iss['reason']}")
    print()
