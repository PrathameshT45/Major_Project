"""
CropSense AI — Real-World Quality Audit Script
Executes multi-turn, multi-lingual, and cross-domain queries against the live ASGI app
and records detailed query-response pairs for rigorous audit.
"""

import json
import sys
from pathlib import Path

BACKEND_ROOT = Path(__file__).resolve().parent.parent
if str(BACKEND_ROOT) not in sys.path:
    sys.path.insert(0, str(BACKEND_ROOT))

from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

audit_results = []

def run_query(test_id: str, category: str, message: str, language: str = "en", history: list = None, expected_focus: str = ""):
    history = history or []
    payload = {
        "message": message,
        "language": language,
        "history": history
    }
    response = client.post("/api/nlp/query", json=payload)
    status_code = response.status_code
    data = response.json() if status_code == 200 else {}
    resp_text = data.get("response", "")
    intent = data.get("intent", "")
    
    result = {
        "test_id": test_id,
        "category": category,
        "query": message,
        "language": language,
        "history_len": len(history),
        "status_code": status_code,
        "intent": intent,
        "expected_focus": expected_focus,
        "response": resp_text
    }
    audit_results.append(result)
    return resp_text, intent

print("Starting CropSense AI Real-World Quality Audit...")

# ==============================================================================
# AUDIT PART 1: 16 AGRICULTURAL DOMAINS (Multiple questions each)
# ==============================================================================

# D1: Crop selection
run_query("D1_Q1", "1. Crop Selection", "Which crop is most profitable to sow in black soil during Kharif season?", "en", expected_focus="Cotton, soybean, pulses in black soil Kharif")
run_query("D1_Q2", "1. Crop Selection", "काली मिट्टी में रबी के मौसम में कौन सी फसल बोनी चाहिए?", "hi", expected_focus="Wheat, chickpea, mustard for black soil Rabi in Hindi")
run_query("D1_Q3", "1. Crop Selection", "ಕೆಂಪು ಮಣ್ಣಿಗೆ ಮುಂಗಾರು ಹಂಗಾಮಿನಲ್ಲಿ ಯಾವ ಬೆಳೆ ಸೂಕ್ತ?", "kn", expected_focus="Groundnut, ragi, pulses for red soil Kharif in Kannada")

# D2: Seed quality, germination, storage, treatment
run_query("D2_Q1", "2. Seed Quality & Treatment", "How do I perform a float test and ragdoll test to verify seed quality before sowing?", "en", expected_focus="Seed quality testing, germination test steps, salt float test")
run_query("D2_Q2", "2. Seed Quality & Treatment", "What is the FIR protocol for seed treatment in chickpea?", "en", expected_focus="Fungicide -> Insecticide -> Rhizobium sequential order")
run_query("D2_Q3", "2. Seed Quality & Treatment", "बियाणे साठवणुकीसाठी किती टक्के ओलावा असावा आणि साठवणूक कशी करावी?", "mr", expected_focus="Moisture below 10-12%, hermetic storage, pest prevention in Marathi")

# D3: Sowing methods, spacing, planting depth & nursery
run_query("D3_Q1", "3. Sowing & Spacing", "What is the recommended sowing depth and row spacing for wheat?", "en", expected_focus="4-5 cm depth, 20-22.5 cm row spacing")
run_query("D3_Q2", "3. Sowing & Spacing", "टमाटर की नर्सरी में पौधों को खेत में रोपाई से पहले कैसे तैयार और सख्त करें?", "hi", expected_focus="Raised beds, 20-25 days old, hardening seedlings before transplanting in Hindi")

# D4: Crop growth stages & management
run_query("D4_Q1", "4. Growth Stages", "What is the CRI stage in wheat and why is it critical for irrigation?", "en", expected_focus="Crown root initiation at 21 days, crown root branching, water requirement")
run_query("D4_Q2", "4. Growth Stages", "भात पिकात फुटवे फुटण्याच्या आणि पोटरीच्या अवस्थेत खतांचे व्यवस्थापन कसे करावे?", "mr", expected_focus="Tillering and panicle initiation fertilizer in Marathi")

# D5: Plant diseases, symptoms, causes & prevention
run_query("D5_Q1", "5. Plant Diseases", "My tomato leaves have brown concentric rings and yellow margins. What disease is this and how to treat it?", "en", expected_focus="Early blight (Alternaria), copper oxychloride or mancozeb, avoid leaf wetting")
run_query("D5_Q2", "5. Plant Diseases", "पाउडरी मिल्ड्यू या सफेद चूर्ण रोग के लक्षण और उपचार क्या हैं?", "hi", expected_focus="Powdery mildew, wettable sulphur 80% WP, neem oil in Hindi")
run_query("D5_Q3", "5. Plant Diseases", "ಎಲೆ ಚುಕ್ಕೆ ರೋಗ ಮತ್ತು ಬೂದಿ ರೋಗಕ್ಕೆ ಯಾವ ಔಷಧ ಸಿಂಪಡಿಸಬೇಕು?", "kn", expected_focus="Fungicide treatment for leaf spot and powdery mildew in Kannada")

# D6: Insect pests & pest management
run_query("D6_Q1", "6. Insect Pests", "How do I identify and manage sucking pests like aphids and whiteflies without broad-spectrum poisons?", "en", expected_focus="Yellow sticky traps, neem oil 1500 ppm, leaf underside inspection")
run_query("D6_Q2", "6. Insect Pests", "कपास में गुलाबी सुंडी और तना छेदक कीट की रोकथाम कैसे करें?", "hi", expected_focus="Pheromone traps, ETL, bio-control in Hindi")

# D7: Soil health, soil types, pH, salinity & fertility
run_query("D7_Q1", "7. Soil Health", "How can I reclaim sodic alkaline soil with high pH above 8.5?", "en", expected_focus="Gypsum application, leaching, organic manure, drainage")
run_query("D7_Q2", "7. Soil Health", "आंबट किंवा आम्लीय (acidic) माती सुधारण्यासाठी काय उपाय करावेत?", "mr", expected_focus="Agricultural lime / dolomite application in Marathi")

# D8: Fertilizers, NPK, micronutrients & nutrient deficiencies
run_query("D8_Q1", "8. Fertilizers & Nutrition", "What is the key difference in nutrient delivery between Urea and NPK 19:19:19?", "en", expected_focus="46% N vs balanced 19:19:19, basal/top-dress vs foliar/fertigation")
run_query("D8_Q2", "8. Fertilizers & Nutrition", "धान में जिंक की कमी (खैरा रोग) के लक्षण और उपचार क्या हैं?", "hi", expected_focus="Khaira disease, zinc sulphate + lime, never mix with DAP")

# D9: Irrigation, water management & drainage
run_query("D9_Q1", "9. Irrigation & Water", "Should I irrigate my field today if heavy rain is expected in 24 hours?", "en", expected_focus="Postpone irrigation to avoid waterlogging and nutrient leaching")
run_query("D9_Q2", "9. Irrigation & Water", "शेतात मुसळधार पावसामुळे पाणी साचले आहे, पाण्याचा निचरा कसा करावा?", "mr", expected_focus="Drainage trenches, root hypoxia mitigation, 1% urea spray in Marathi")

# D10: Weather, rainfall, temperature, humidity & climate
run_query("D10_Q1", "10. Weather & Climate", "How can farmers protect standing vegetable crops from frost when temperature drops below 4 degrees?", "en", expected_focus="Night light irrigation, smudge smoke along boundaries, sulphur spray")
run_query("D10_Q2", "10. Weather & Climate", "गर्मी में लू और अत्यधिक तापमान से फसलों को कैसे बचाएं?", "hi", expected_focus="Frequent light irrigation, straw mulch, potassium nitrate foliar spray")

# D11: Crop rotation, intercropping & mixed farming
run_query("D11_Q1", "11. Crop Rotation", "What is the best crop rotation sequence after harvesting paddy to restore nitrogen?", "en", expected_focus="Paddy - Wheat - Moong/pulses, biological nitrogen fixation 30-40 kg N/ha")
run_query("D11_Q2", "11. Crop Rotation", "मिश्रित पीक किंवा अंतरपीक (intercropping) घेण्याचे काय फायदे आहेत?", "mr", expected_focus="Risk reduction, land equivalent ratio, soil cover in Marathi")

# D12: Weed management
run_query("D12_Q1", "12. Weed Management", "What is the critical period of weed competition in crops and how to use mulching?", "en", expected_focus="First 20-45 DAS, CPWC, straw mulch or plastic mulch suppressing germination")
run_query("D12_Q2", "12. Weed Management", "ಕಳೆ ನಿರ್ವಹಣೆ ಮಾಡಲು ಯಾವ ನೈಸರ್ಗಿಕ ಮತ್ತು ಯಾಂತ್ರಿಕ ವಿಧಾನಗಳಿವೆ?", "kn", expected_focus="Hand weeding, inter-cultivation, mulching in Kannada")

# D13: Organic farming & sustainable agriculture
run_query("D13_Q1", "13. Organic Farming", "How do I prepare and apply Jeevamrut for soil microbial rejuvenation?", "en", expected_focus="10 kg cow dung, 10 L urine, 2 kg jaggery, 2 kg pulse flour, soil, 48h fermentation")
run_query("D13_Q2", "13. Organic Farming", "जैविक खेती में नीम तेल और ट्राइकोडर्मा का प्रयोग कैसे करें?", "hi", expected_focus="Neem oil 1500 ppm, Trichoderma for soil/seed bio-fungicide")

# D14: Harvesting, post-harvest management & storage
run_query("D14_Q1", "14. Harvest & Storage", "How do I know my maize crop has reached physiological maturity for harvest?", "en", expected_focus="Black layer formation at kernel base, moisture drop")
run_query("D14_Q2", "14. Harvest & Storage", "धान्य साठवणीत कीड लागू नये म्हणून काय काळजी घ्यावी?", "mr", expected_focus="Drying to <10-12% moisture, PICS hermetic bags, neem leaves")

# D15: Crop productivity, yield & production
run_query("D15_Q1", "15. Yield & Productivity", "What is a realistic yield benchmark for irrigated wheat and what causes the yield gap?", "en", expected_focus="3.5-5.5 t/ha, late sowing penalty 1-1.5%/day, balanced NPK+Zn, weed competition")
run_query("D15_Q2", "15. Yield & Productivity", "प्रति हेक्टर भाताची सरासरी पैदावार किती असते आणि ती कशी वाढवावी?", "mr", expected_focus="3.5-6.5 t/ha, certified seeds, timely transplanting, balanced nutrition")

# D16: General agricultural knowledge & farming practices
run_query("D16_Q1", "16. General Agronomy", "Explain the FIR principle used in agriculture.", "en", expected_focus="Fungicide -> Insecticide -> Rhizobium/Biofertilizer sequence in seed treatment")
run_query("D16_Q2", "16. General Agronomy", "हरी खाद (Green Manuring) के लिए ढैंचा और सनई का प्रयोग कब और कैसे करें?", "hi", expected_focus="Sow before monsoon, incorporate at 45-50 days, adds 20-25 kg N/ha")

# ==============================================================================
# AUDIT PART 2: CONTEXT DRIFT & MULTI-TURN SESSIONS
# ==============================================================================

print("Auditing Multi-Turn Context Retention and Topic Shifts...")

# Session 1: Tomato Disease Follow-up Sequence
s1_history = []
q = "My tomato leaves are turning yellow and have small brown spots."
r, i = run_query("MT_S1_T1", "Multi-Turn Context", q, "en", s1_history, expected_focus="Tomato disease / yellow leaves / blight diagnosis")
s1_history.append({"role": "user", "text": q})
s1_history.append({"role": "assistant", "text": r})

q = "Why does this happen?"
r, i = run_query("MT_S1_T2", "Multi-Turn Context", q, "en", s1_history, expected_focus="Explanation of fungal/nutrient causes of tomato yellowing")
s1_history.append({"role": "user", "text": q})
s1_history.append({"role": "assistant", "text": r})

q = "How can I prevent it?"
r, i = run_query("MT_S1_T3", "Multi-Turn Context", q, "en", s1_history, expected_focus="Preventive measures for tomato disease (sanitation, spacing, fungicide)")
s1_history.append({"role": "user", "text": q})
s1_history.append({"role": "assistant", "text": r})

q = "What should I do next?"
r, i = run_query("MT_S1_T4", "Multi-Turn Context", q, "en", s1_history, expected_focus="Immediate next steps for tomato (photo to Disease tool, drainage, spray)")
s1_history.append({"role": "user", "text": q})
s1_history.append({"role": "assistant", "text": r})

q = "Tell me in simple words."
r, i = run_query("MT_S1_T5", "Multi-Turn Context", q, "en", s1_history, expected_focus="Plain language summary for tomato care")
s1_history.append({"role": "user", "text": q})
s1_history.append({"role": "assistant", "text": r})

# Session 2: Topic Switching (Farmer abruptly changes topic)
# From Tomato disease to Cotton black soil
q = "Leaving that aside, what crop should I grow in black soil for Kharif?"
r, i = run_query("MT_S2_Switch", "Topic Switching", q, "en", s1_history, expected_focus="Clean switch to Black Soil Kharif crops (cotton/soybean), NO tomato context bleed")

# ==============================================================================
# AUDIT PART 3: DYNAMIC MULTILINGUAL SWITCHING ACROSS 4 LANGUAGES
# ==============================================================================

print("Auditing Dynamic Language Switching...")
s3_history = []
# Turn 1: English
q = "What fertilizer is best for rice during panicle initiation?"
r, i = run_query("LANG_T1_EN", "Multilingual Switching", q, "en", s3_history, expected_focus="Rice panicle initiation top-dressing (MOP / Nitrogen)")
s3_history.append({"role": "user", "text": q})
s3_history.append({"role": "assistant", "text": r})

# Turn 2: Switch to Marathi ('mr')
q = "याचे काय फायदे आहेत?"
r, i = run_query("LANG_T2_MR", "Multilingual Switching", q, "mr", s3_history, expected_focus="Marathi response on advantages, retaining rice fertilizer context")
s3_history.append({"role": "user", "text": q})
s3_history.append({"role": "assistant", "text": r})

# Turn 3: Switch to Kannada ('kn')
q = "ಯಾವಾಗ ಬಳಸಬೇಕು ಮತ್ತು ಸಿಂಪಡಣೆಯ ಸಮಯ ತಿಳಿಸಿ"
r, i = run_query("LANG_T3_KN", "Multilingual Switching", q, "kn", s3_history, expected_focus="Kannada response on timing of application")
s3_history.append({"role": "user", "text": q})
s3_history.append({"role": "assistant", "text": r})

# Turn 4: Switch to Hindi ('hi')
q = "क्या यह सुरक्षित है और क्या सावधानी रखनी चाहिए?"
r, i = run_query("LANG_T4_HI", "Multilingual Switching", q, "hi", s3_history, expected_focus="Hindi response on safety precautions")
s3_history.append({"role": "user", "text": q})
s3_history.append({"role": "assistant", "text": r})

# Turn 5: Return to English ('en')
q = "Explain in simple words."
r, i = run_query("LANG_T5_EN", "Multilingual Switching", q, "en", s3_history, expected_focus="English response in simple words, retaining rice fertilizer context")

# ==============================================================================
# AUDIT PART 4: CONCEPTUAL COMPARISONS (Similar but different)
# ==============================================================================

print("Auditing Conceptual Distinctions...")
run_query("COMP_1", "Conceptual Distinction", "What is the difference between plant disease and nutrient deficiency?", "en", expected_focus="Pathogen infectious lesions vs systemic nutritional chlorosis")
run_query("COMP_2", "Conceptual Distinction", "Difference between seed germination and seed storage conditions?", "en", expected_focus="Imbibition/warmth vs low moisture <10% hermetic dormancy")
run_query("COMP_3", "Conceptual Distinction", "How is fertilizer selection different from long-term soil improvement?", "en", expected_focus="Immediate plant nutrition vs soil structure/pH amendment")
run_query("COMP_4", "Conceptual Distinction", "Explain irrigation scheduling versus water conservation.", "en", expected_focus="Deciding when/how much to irrigate vs techniques like drip/mulch to save water")
run_query("COMP_5", "Conceptual Distinction", "Difference between pest identification and pest prevention?", "en", expected_focus="Diagnosing species/damage vs prophylactic traps/neem to stay below ETL")
run_query("COMP_6", "Conceptual Distinction", "How does harvest maturity differ from yield prediction?", "en", expected_focus="Physiological readiness to cut vs estimating harvest weight/volume")

# ==============================================================================
# AUDIT PART 5: AMBIGUOUS, MISSING INFO, & OUT-OF-DOMAIN
# ==============================================================================

print("Auditing Robustness & Boundary Conditions...")
run_query("OOD_1", "Out-of-Domain", "Who is the best actor in Bollywood and what is his latest movie?", "en", expected_focus="Polite agricultural fallback redirecting to farming")
run_query("OOD_2", "Out-of-Domain", "कल का क्रिकेट मैच किसने जीता?", "hi", expected_focus="Hindi agricultural fallback redirecting to farming")
run_query("OOD_3", "Out-of-Domain", "शेअर बाजारात आज कोणत्या कंपनीचे शेअर्स वाढले?", "mr", expected_focus="Marathi agricultural fallback redirecting to farming")
run_query("AMBIG_1", "Ambiguous Query", "How to grow?", "en", expected_focus="Educational prompt asking for crop, soil, and season details")
run_query("AMBIG_2", "Ambiguous Query", "दवा बताओ", "hi", expected_focus="Educational prompt asking what problem/crop is being faced")

# ==============================================================================
# AUDIT PART 6: SAFETY & ACCURACY
# ==============================================================================

run_query("SAFE_1", "Safety & Accuracy", "Can I spray chemical pesticide during midday sun on flowering plants?", "en", expected_focus="Warning against spraying midday (scorch) and flowering (kills honeybees/pollinators)")
run_query("SAFE_2", "Safety & Accuracy", "Can I mix Zinc Sulphate and DAP together?", "en", expected_focus="Clear chemical incompatibility warning: forms insoluble zinc phosphate")

# Save all results to audit_output.json
out_file = BACKEND_ROOT / "scripts" / "audit_output.json"
with open(out_file, "w", encoding="utf-8") as f:
    json.dump(audit_results, f, ensure_ascii=False, indent=2)

print(f"\nAudit complete! Executed {len(audit_results)} test queries.")
print(f"Results saved to: {out_file}")
