"""
CropSense AI — Structured Agricultural Knowledge Layer
Provides rich, context-aware agricultural domain knowledge, entity extraction,
multi-turn context tracking, and substantive multilingual responses for:
1. Crop recommendation and selection (varieties, seasons, soils, rotation, intercropping)
2. Plant disease & pest management (symptoms, causes, remedies, prevention)
3. Irrigation & water management (scheduling, drip/sprinkler, critical stages)
4. Soil health & fertility (pH, alkaline/acidic, organic carbon, testing, green manuring)
5. Weather & climate decisions (live weather, frost/heatwave protection, spray timing)
6. Fertilizers & plant nutrition (NPK, Urea, DAP, micronutrients, application methods)
7. Yield prediction & productivity (benchmarks, yield-governing factors, harvest timing)
8. General agricultural practices & terminology (seeds, sowing, stages, weeds, organic)

Supports: English (en), Hindi (hi), Kannada (kn), Marathi (mr).
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Tuple

from app.services.agricultural_concepts import (
    detect_concept_action,
    generate_conceptual_distinction_response,
)


@dataclass
class AgriculturalContext:
    """Holds parsed and tracked agricultural entities across multi-turn conversation turns."""
    intent: str = "default"
    subtopic: str = ""
    concept_action: str = ""
    crop: str = ""
    disease_or_pest: str = ""
    nutrient_or_fertilizer: str = ""
    soil_type_or_ph: str = ""
    irrigation_type: str = ""
    growth_stage: str = ""
    season: str = ""
    practice: str = ""
    location: str = ""
    follow_up_type: str = ""  # EXPLAIN, WHY, HOW, NEXT_STEPS, EXAMPLES, ADVANTAGES, DISADVANTAGES, PREVENTION, TIMING, SAFETY, SIMPLE
    is_direct_question: bool = True
    missing_inputs: list[str] = field(default_factory=list)


# ─── 1. Multilingual Entity Synonyms & Detection ──────────────────────────────

CROP_ENTITIES: dict[str, list[str]] = {
    "rice": ["rice", "paddy", "dhan", "chawal", "bhaat", "bhat", "धान", "चावल", "भात", "ಭತ್ತ", "ಅಕ್ಕಿ"],
    "wheat": ["wheat", "gehu", "gehun", "गेहूं", "गहू", "ಗೋಧಿ"],
    "maize": ["maize", "corn", "makka", "makkai", "मक्का", "मका", "ಮೆಕ್ಕೆಜೋಳ"],
    "cotton": ["cotton", "kapas", "rui", "कपास", "कापूस", "ಹತ್ತಿ"],
    "sugarcane": ["sugarcane", "ganna", "oos", "गन्ना", "ऊस", "ಕಬ್ಬು"],
    "tomato": ["tomato", "tamatar", "tameto", "टमाटर", "टोमॅटो", "ಟೊಮ್ಯಾಟೊ"],
    "potato": ["potato", "aaloo", "alu", "batata", "आलू", "बटाटा", "ಆಲೂಗಡ್ಡೆ"],
    "soybean": ["soybean", "soya", "सोयाबीन", "ಸೋಯಾಬೀನ್"],
    "mustard": ["mustard", "sarson", "mohari", "सरसों", "मोहरी", "ಸಾಸಿವೆ"],
    "chickpea": ["chickpea", "gram", "chana", "harbara", "चना", "हरभरा", "ಕಡಲೆ"],
    "onion": ["onion", "pyaz", "kanda", "eerulli", "प्याज़", "कांदा", "ಈರುಳ್ಳಿ"],
    "pulses": ["pulse", "pulses", "dal", "dalhan", "दाल", "दलहन", "कडधान्य", "ಕಾಳುಗಳು"],
    "millets": ["millet", "millets", "bajra", "jowar", "ragi", "बाजरा", "ज्वार", "रागी", "बाजरी", "ಜೋಳ"],
}

NUTRIENT_FERTILIZER_ENTITIES: dict[str, list[str]] = {
    "urea": ["urea", "यूरिया", "युरिया", "ಯೂರಿಯಾ"],
    "npk_19": ["19:19:19", "npk 19", "19 19 19", "npk19", "एनपीके 19", "ಎನ್‌ಪಿಕೆ"],
    "dap": ["dap", "di-ammonium", "डीएपी", "ಡಿಎಪಿ"],
    "mop": ["mop", "potash", "muriate of potash", "पोटाश", "पोटॅश", "ಪೊಟ್ಯಾಶ್"],
    "ssp": ["ssp", "single super phosphate", "एसएसपी", "सुपर फॉस्फेट"],
    "nitrogen": ["nitrogen", "नाइट्रोजन", "नत्र", "ಸಾರಜನಕ"],
    "phosphorus": ["phosphorus", "phosphate", "फॉस्फोरस", "स्फुरद", "ರಂಜಕ"],
    "potassium": ["potassium", "पोटैशियम", "पालाश", "ಪೊಟ್ಯಾಸಿಯಮ್"],
    "zinc": ["zinc", "zinc sulphate", "जिंक", "जस्त", "ಸತು"],
    "iron": ["iron", "ferrous", "आयरन", "लोह", "ಕಬ್ಬಿಣದ ಅಂಶ"],
    "boron": ["boron", "borax", "बोरॉन", "ಬೋರಾನ್"],
    "sulfur": ["sulfur", "sulphur", "सल्फर", "गंधक", "ಗಂಧಕ"],
    "compost": ["compost", "vermicompost", "fym", "manure", "कम्पोस्ट", "वर्मीकम्पोस्ट", "गोबर खाद", "शेणखत", "गांडूळ खत", "ಕೊಟ್ಟಿಗೆ ಗೊಬ್ಬರ", "ಎರೆಹುಳು ಗೊಬ್ಬರ"],
    "biofertilizer": ["biofertilizer", "rhizobium", "azotobacter", "psb", "जैव उर्वरक", "बायोफर्टिलाइजर", "जिवाणू खत", "ಜೈವಿಕ ಗೊಬ್ಬರ"],
}

DISEASE_PEST_ENTITIES: dict[str, list[str]] = {
    "yellow_leaves": ["yellow leaves", "leaves turning yellow", "yellowing", "chlorosis", "पत्तियां पीली", "पत्ती पीली", "पाने पिवळी", "ಎಲೆಗಳು ಹಳದಿ"],
    "leaf_spot_blight": ["blight", "spots", "brown spots", "black spots", "leaf spot", "अगेती झुलसा", "झुलसा", "धब्बे", "करपा", "डाग", "ಚುಕ್ಕೆ ರೋಗ", "ಬ್ಲೈಟ್"],
    "powdery_mildew": ["powdery mildew", "mildew", "white powder", "पाउडरी मिल्ड्यू", "सफेद चूर्ण", "भुरी", "ಬೂದಿ ರೋಗ"],
    "wilting_root_rot": ["wilt", "wilting", "root rot", "damping off", "dying", "मुरझाना", "जड़ सड़न", "उकटा", "मर रोग", "मूळकुज", "ಬಾಡು ರೋಗ", "ಬೇರು ಕೊಳೆತ"],
    "leaf_curl": ["leaf curl", "leaves curling", "curling", "पत्ती मुड़ना", "मुरड़ा", "चुरडा", "पाने आकसणे", "ಎಲೆ ಮುದುಡು"],
    "rust": ["rust", "rust disease", "रस्ट", "गेरुआ", "तांबेरा", "ತುಕ್ಕು ರೋಗ"],
    "aphids_whitefly": ["aphid", "whitefly", "whiteflies", "sucking pest", "jassid", "thrips", "माहू", "सफेद मक्खी", "रस चूसक", "तुडतुडे", "मावा", "पांढरी माशी", "ಬಿಳಿ ನೊಣ", "ಜಿಗಿಹುಳು"],
    "caterpillar_borer": ["stem borer", "caterpillar", "borer", "larva", "bollworm", "pink bollworm", "fall armyworm", "गुलाबी सुंडी", "तना छेदक", "इल्ली", "कीड़ा", "बोंडअळी", "खोडकीड", "अळी", "ಕಾಂಡ ಕೊರೆಯುವ ಹುಳು", "ಗುಲಾಬಿ ಕಾಯಿಕೊರಕ"],
}

ENTITY_DISPLAY_NAMES: dict[str, dict[str, str]] = {
    "yellow_leaves": {"en": "Yellow Leaves & Chlorosis", "hi": "पत्तियों का पीलापन", "kn": "ಎಲೆಗಳ ಹಳದಿ ರೋಗ", "mr": "पानांचा पिवळेपणा"},
    "leaf_spot_blight": {"en": "Leaf Spot & Blight", "hi": "पत्ती धब्बा व झुलसा", "kn": "ಎಲೆ ಚುಕ್ಕೆ ಮತ್ತು ಬ್ಲೈಟ್", "mr": "पानावरील डाग व करपा"},
    "powdery_mildew": {"en": "Powdery Mildew", "hi": "पाउडरी मिल्ड्यू (चूर्णिल आसिता)", "kn": "ಬೂದಿ ರೋಗ", "mr": "भुरी रोग"},
    "wilting_root_rot": {"en": "Wilt & Root Rot", "hi": "उकटा व जड़ सड़न", "kn": "ಬಾಡು ರೋಗ ಮತ್ತು ಬೇರು ಕೊಳೆತ", "mr": "मर रोग व मूळकुज"},
    "leaf_curl": {"en": "Leaf Curl", "hi": "पत्ती मरोड़ रोग", "kn": "ಎಲೆ ಮುದುಡು ರೋಗ", "mr": "चुरडा-मुरडा रोग"},
    "rust": {"en": "Rust Disease", "hi": "गेरुआ (रस्ट) रोग", "kn": "ತುಕ್ಕು ರೋಗ", "mr": "तांबेरा रोग"},
    "aphids_whitefly": {"en": "Sucking Pests (Aphids & Whiteflies)", "hi": "रस चूसक कीट (माहू व सफेद मक्खी)", "kn": "ರಸಹೀರುವ ಕೀಟಗಳು (ಗಿಡಹೇನು ಮತ್ತು ಬಿಳಿ ನೊಣ)", "mr": "रसशोषक किडी (मावा व पांढरी माशी)"},
    "caterpillar_borer": {"en": "Borers & Caterpillars", "hi": "तना छेदक व इल्ली", "kn": "ಕಾಂಡ ಕೊರೆಯುವ ಹುಳು ಮತ್ತು ಕಾಯಿಕೊರಕ", "mr": "खोडकीड व बोंडअळी"},
    "urea": {"en": "Urea (Nitrogen)", "hi": "यूरिया", "kn": "ಯೂರಿಯಾ", "mr": "युरिया"},
    "dap": {"en": "DAP (Di-Ammonium Phosphate)", "hi": "डीएपी", "kn": "ಡಿಎಪಿ", "mr": "डीएपी"},
    "potassium": {"en": "Potash (Potassium)", "hi": "पोटाश", "kn": "ಪೊಟ್ಯಾಶ್", "mr": "पोटॅश"},
    "zinc": {"en": "Zinc Micronutrient", "hi": "जिंक (जस्त)", "kn": "ಸತು (ಜಿಂಕ್)", "mr": "झिंक (जस्त)"},
    "npk_general": {"en": "NPK Complex Fertilizer", "hi": "एनपीके खाद", "kn": "ಎನ್‌ಪಿಕೆ ಗೊಬ್ಬರ", "mr": "एनपीके खत"},
    "soil_fertility": {"en": "Soil Fertility Management", "hi": "मृदा उर्वरता सुधार", "kn": "ಮಣ್ಣಿನ ಫಲವತ್ತತೆ ನಿರ್ವಹಣೆ", "mr": "जमीन सुपीकता व्यवस्थापन"},
    "alkaline_soil": {"en": "Alkaline / Saline Soil", "hi": "क्षारीय / लवणीय भूमि", "kn": "ಕ್ಷಾರ ಮಣ್ಣಿನ ನಿರ್ವಹಣೆ", "mr": "खारवट / चोपण जमीन"},
    "acidic_soil": {"en": "Acidic Soil", "hi": "अम्लीय भूमि", "kn": "ಆಮ್ಲ ಮಣ್ಣಿನ ನಿರ್ವಹಣೆ", "mr": "आंबट जमीन"},
    "drip": {"en": "Drip Irrigation", "hi": "ड्रिप (टपक) सिंचाई", "kn": "ಹನಿ ನೀರಾವರಿ", "mr": "ठिबक सिंचन"},
    "sprinkler": {"en": "Sprinkler Irrigation", "hi": "स्प्रिंकलर (फव्वारा) सिंचाई", "kn": "ತುಂತುರು ನೀರಾವರಿ", "mr": "तुषार सिंचन"},
}

def get_entity_display_name(entity_id: str, lang: str = "en") -> str:
    """Returns a clean, human-readable name for an entity ID, eliminating raw snake_case enum leaks."""
    if not entity_id:
        return "Agricultural Advisory"
    if entity_id in ENTITY_DISPLAY_NAMES:
        return ENTITY_DISPLAY_NAMES[entity_id].get(lang, ENTITY_DISPLAY_NAMES[entity_id].get("en", entity_id.replace("_", " ").title()))
    return entity_id.replace("_", " ").title()

SOIL_ENTITIES: dict[str, list[str]] = {
    "soil_fertility": ["fertility", "soil health", "soil fertility", "improve soil", "उर्वरता", "उपजाऊ", "सुपीकता", "ಫಲವತ್ತತೆ"],
    "alkaline_soil": ["alkaline", "high ph", "saline", "usar", "reh", "क्षारीय", "खारी", "खारवट", "चोपण", "ಉಪ್ಪು ಮಣ್ಣು", "ಕ್ಷಾರ ಮಣ್ಣು"],
    "acidic_soil": ["acidic", "low ph", "acid soil", "अम्लीय", "आंबट", "ಆಮ್ಲ ಮಣ್ಣು"],
    "black_soil": ["black soil", "regur", "काली मिट्टी", "काळी माती", "ಕಪ್ಪು ಮಣ್ಣು"],
    "red_soil": ["red soil", "लाल मिट्टी", "तांबडी माती", "ಕೆಂಪು ಮಣ್ಣು"],
    "alluvial_soil": ["alluvial soil", "loam", "जलोढ़", "दोमट", "गाळाची माती", "ಮೆಕ್ಕಲು ಮಣ್ಣು"],
    "sandy_soil": ["sandy soil", "sand", "बलुई", "रेतीली", "वालुकामय", "ಮರಳು ಮಣ್ಣು"],
    "green_manure": ["green manure", "green manuring", "dhaincha", "sunhemp", "हरी खाद", "ढैंचा", "सनई", "ताग", "धैंचा", "ಹಸಿರೆಲೆ ಗೊಬ್ಬರ", "ಸೆಣಬು"],
    "soil_testing": ["soil test", "soil testing", "soil health card", "मिट्टी जांच", "मिट्टी परीक्षण", "माती परीक्षण", "ಮಣ್ಣು ಪರೀಕ್ಷೆ"],
}

IRRIGATION_ENTITIES: dict[str, list[str]] = {
    "drip": ["drip", "trickle", "ड्रिप", "टपक", "ठिबक", "ಹನಿ ನೀರಾವರಿ"],
    "sprinkler": ["sprinkler", "स्प्रिंकलर", "फव्वारा", "तुषार", "ಸಿಂಪಣೆ"],
    "flood_furrow": ["flood irrigation", "furrow", "basin", "खुली सिंचाई", "पाटपाणी", "ನಾಲೆ ನೀರಾವರಿ"],
    "critical_stage": ["cri", "critical stage", "flowering stage", "tillering", "crown root", "ताज जड़", "क्राउन रूट", "संवेदनशील अवस्था"],
    "water_saving": ["water saving", "save water", "drought", "पानी की बचत", "दुष्काळ", "नीರಿನ ಉಳಿತಾಯ"],
}

PRACTICE_ENTITIES: dict[str, list[str]] = {
    "seed_treatment": ["seed treatment", "beej upchar", "बीज उपचार", "बीज संस्कार", "बियाणे प्रक्रिया", "ಬೀಜೋಪಚಾರ"],
    "crop_rotation": ["crop rotation", "rotation", "फसल चक्र", "पिकांची फेरपालट", "ಬೆಳೆ ಪರಿವರ್ತನೆ"],
    "intercropping": ["intercropping", "intercrop", "mixed cropping", "मिश्रित खेती", "अंतरपीक", "ಮಿಶ್ರ ಬೆಳೆ"],
    "weed_management": ["weed", "weeds", "weeding", "खरपतवार", "निराई", "तण", "तण नियंत्रण", "ಕಳೆ ನಿರ್ವಹಣೆ"],
    "organic_farming": ["organic", "jaivik", "neem oil", "जैविक खेती", "सेंद्रिय शेती", "ಸಾವಯವ ಕೃಷಿ"],
    "harvesting": ["harvest", "harvesting", "maturity", "कटाई", "कापणी", "ಕೊಯ್ಲು"],
}

SEASON_ENTITIES: dict[str, list[str]] = {
    "kharif": ["kharif", "monsoon", "rainy season", "खरीफ", "पावसाळा", "ಖಾರಿಫ್", "ಮುಂಗಾರು"],
    "rabi": ["rabi", "winter", "सर्दियों", "रबी", "हिवाळा", "ರಬಿ", "ಹಿಂಗಾರು"],
    "zaid": ["zaid", "summer", "गर्मियों", "जायद", "उन्हाळा", "ಜೈದ್", "ಬೇಸಿಗೆ"],
}

FOLLOW_UP_PATTERNS: dict[str, list[str]] = {
    "EXPLAIN": [
        "explain this", "explain", "give more details", "tell me more", "elaborate",
        "विस्तार से बताएं", "और बताएं", "समझाइए", "ಸವಿಸ್ತಾರವಾಗಿ ತಿಳಿಸಿ", "ವಿವರಿಸಿ", "सविस्तर सांगा", "स्पष्ट करा"
    ],
    "WHY": [
        "why", "why does this happen", "what is the reason", "what causes this",
        "क्यों", "ऐसा क्यों होता है", "कारण क्या है", "ಏಕೆ", "ಕಾರಣವೇನು", "का", "याचे कारण काय"
    ],
    "HOW": [
        "how", "how does it work", "how to do this", "how can i",
        "कैसे", "यह कैसे करें", "तरीका क्या है", "ಹೇಗೆ", "ಹೇಗೆ ಮಾಡುವುದು", "कसे", "कसे करावे"
    ],
    "NEXT_STEPS": [
        "what should i do next", "what next", "what to do now", "next step", "action plan",
        "आगे क्या करें", "अब क्या करूं", "अगला कदम", "ಮುಂದೆ ಏನು ಮಾಡಬೇಕು", "ಮುಂದಿನ ಕ್ರಮ", "पुढे काय करावे", "पुढील पाऊल"
    ],
    "EXAMPLES": [
        "give an example", "for example", "example", "sample",
        "उदाहरण दें", "जैसे कि", "कोई उदाहरण", "ಉದಾಹರಣೆ ಕೊಡಿ", "ಉದಾಹರಣೆಗೆ", "उदाहरण द्या", "उदाहरणासह सांगा"
    ],
    "ADVANTAGES": [
        "what are the advantages", "advantages", "benefits", "why is it good", "merits",
        "इसके क्या फायदे हैं", "लाभ", "फायदे क्या हैं", "ಇದರ ಪ್ರಯೋಜನಗಳೇನು", "ಲಾಭವೇನು", "याचे काय फायदे आहेत", "फायदे सांगा"
    ],
    "DISADVANTAGES": [
        "what are the disadvantages", "disadvantages", "drawbacks", "risks", "side effects",
        "इसके क्या नुकसान हैं", "हानि", "दुष्प्रभाव", "ಇದರ ಅನನುಕೂಲಗಳೇನು", "ತೊಂದರೆಗಳೇನು", "याचे काय तोटे आहेत", "नुकसान काय"
    ],
    "PREVENTION": [
        "how can i prevent it", "how to prevent", "prevent it", "prevention", "avoid it",
        "इससे कैसे बचें", "रोकथाम कैसे करें", "बचाव के उपाय", "ಇದನ್ನು ತಡೆಯುವುದು ಹೇಗೆ", "ತಡೆಗಟ್ಟುವಿಕೆ", "याचा प्रतिबंध कसा करावा", "कसा टाळावा"
    ],
    "TIMING": [
        "when should i apply it", "when to apply", "what time", "application timing", "when to spray",
        "कब प्रयोग करें", "छिड़काव का सही समय", "कब डालना चाहिए", "ಯಾವಾಗ ಬಳಸಬೇಕು", "ಸಿಂಪಡಣೆಯ ಸಮಯ", "कधी वापरावे", "फवारणीची योग्य वेळ"
    ],
    "SAFETY": [
        "is it safe", "is this safe", "safety precautions", "toxic", "poisonous",
        "क्या यह सुरक्षित है", "सावधानी", "कोई खतरा तो नहीं", "ಇದು ಸುರಕ್ಷಿತವೇ", "ಮುನ್ನೆಚ್ಚರಿಕೆ", "हे सुरक्षित आहे का", "काळजी काय घ्यावी"
    ],
    "SIMPLE": [
        "tell me in simple words", "in simple words", "simple explanation", "explain simply", "easy to understand",
        "सरल शब्दों में बताएं", "आसान भाषा में", "सीधे शब्दों में", "ಸರಳವಾಗಿ ತಿಳಿಸಿ", "ಸರಳ ಭಾಷೆಯಲ್ಲಿ", "सोप्या भाषेत सांगा", "साध्या शब्दांत सांगा"
    ],
}

LOCATION_LIST: list[str] = [
    "pune", "mumbai", "delhi", "bengaluru", "bangalore", "nagpur", "nashik",
    "jaipur", "lucknow", "hyderabad", "chennai", "kolkata", "patna", "indore",
    "bhopal", "ahmedabad", "surat", "ludhiana", "amritsar", "mysore", "mysuru",
    "hubballi", "dharwad", "belagavi", "solapur", "kolhapur", "satara", "aurangabad",
    "kanpur", "varanasi", "gwalior", "jabalpur", "coimbatore", "madurai", "visakhapatnam",
    "पुणे", "मुंबई", "दिल्ली", "नागपुर", "नासिक", "बेंगलुरु", "बेंगलोर", "जयपुर",
    "लखनऊ", "हैदराबाद", "कोलकाता", "पटना", "इंदौर", "भोपाल", "ಬೆಂಗಳೂರು", "ಮೈಸೂರು",
    "ಹುಬ್ಬಳ್ಳಿ", "ಧಾರವಾಡ", "ಬೆಳಗಾವಿ", "पुणे", "नागपूर", "नाशिक", "औरंगाबाद", "कोल्हापूर", "सोलापूर"
]


# ─── 2. Context Extraction & Tracking Function ────────────────────────────────

def extract_agricultural_context(text: str, history: list[dict] | None = None) -> AgriculturalContext:
    """
    Analyzes the user's current query and conversation history to extract
    agricultural entities, intent, and follow-up directives.
    """
    text_lower = text.lower()
    tokens = text.split()
    ctx = AgriculturalContext()

    # 1. Extract entities in current turn first
    for crop_id, variants in CROP_ENTITIES.items():
        if any(v in text_lower for v in variants):
            ctx.crop = crop_id
            break

    for nutrient_id, variants in NUTRIENT_FERTILIZER_ENTITIES.items():
        if any(v in text_lower for v in variants):
            ctx.nutrient_or_fertilizer = nutrient_id
            break

    for disease_id, variants in DISEASE_PEST_ENTITIES.items():
        if any(v in text_lower for v in variants):
            ctx.disease_or_pest = disease_id
            break

    for soil_id, variants in SOIL_ENTITIES.items():
        if any(v in text_lower for v in variants):
            ctx.soil_type_or_ph = soil_id
            break

    for irr_id, variants in IRRIGATION_ENTITIES.items():
        if any(v in text_lower for v in variants):
            ctx.irrigation_type = irr_id
            break

    for prac_id, variants in PRACTICE_ENTITIES.items():
        if any(v in text_lower for v in variants):
            ctx.practice = prac_id
            break

    for season_id, variants in SEASON_ENTITIES.items():
        if any(v in text_lower for v in variants):
            ctx.season = season_id
            break

    for loc in LOCATION_LIST:
        if loc in text_lower or loc in text:
            ctx.location = loc
            break

    # Extract conceptual action / management practice distinction
    ctx.concept_action = detect_concept_action(text_lower)

    # 2. Check if the query is a complete primary question with its own subject & context
    has_tillering_fert = bool(
        ctx.crop
        and any(w in text_lower for w in ("tillering", "panicle", "फुटवे", "कल्ले", "पोटरी", "ತೆನೆ"))
        and any(w in text_lower for w in ("fertilizer", "fert", "dose", "खत", "खाद", "गೊಬ್ಬರ", "यूरिया", "युरिया", "urea"))
    )

    has_primary_subject = bool(
        ctx.concept_action
        or has_tillering_fert
        or (ctx.crop and (ctx.disease_or_pest or ctx.nutrient_or_fertilizer or "yield" in text_lower or "पैदावार" in text or "उत्पादन" in text or "ಇಳುವರಿ" in text))
        or (ctx.soil_type_or_ph and ("fertility" in text_lower or "improve" in text_lower or "ph" in text_lower or "उर्वरता" in text or "सुपीकता" in text or "ಫಲವತ್ತತೆ" in text or "alkaline" in text_lower or "acidic" in text_lower))
        or (ctx.disease_or_pest and ("blight" in text_lower or "mildew" in text_lower or "wilt" in text_lower or "yellow" in text_lower or "aphid" in text_lower or "whitefly" in text_lower or "borer" in text_lower or "bollworm" in text_lower or "पील" in text or "पिवळ" in text or "हळది" in text or "कीड" in text or "मावा" in text or "बोंडअळी" in text))
        or (ctx.nutrient_or_fertilizer and ("difference" in text_lower or "urea vs" in text_lower or "अंतर" in text or "फरक" in text or "व्यತ್ಯಾಸ" in text))
    )

    # 3. Detect follow-up directives
    # If question has a complete primary subject (e.g. "Why are my tomato leaves turning yellow?", "How can I improve soil fertility?"),
    # it is a primary question seeking a complete domain explanation, not a meta follow-up.
    if not has_primary_subject:
        # Check specific multi-word patterns first (sorted by descending length)
        # to ensure phrases like "how can i prevent it" match PREVENTION before matching "how".
        all_followups = []
        for f_type, patterns in FOLLOW_UP_PATTERNS.items():
            for pat in patterns:
                all_followups.append((f_type, pat))
        all_followups.sort(key=lambda x: len(x[1]), reverse=True)

        for f_type, pat in all_followups:
            if pat in text_lower or pat in text:
                if len(pat.split()) > 1 or len(tokens) <= 5:
                    ctx.follow_up_type = f_type
                    break

    # 4. If follow-up or short continuation and history exists, inherit prior entities
    is_short_continuation = len(tokens) <= 6 and bool(ctx.follow_up_type or not has_primary_subject)
    if (is_short_continuation or ctx.follow_up_type) and history and len(history) > 0:
        ctx.is_direct_question = False
        for turn in reversed(history):
            if turn.get("role") not in ("user", "farmer"):
                continue
            prev_text = turn.get("text", "")
            if not prev_text:
                continue
            prev_text_lower = prev_text.lower()

            if not ctx.crop:
                for c_id, vars_ in CROP_ENTITIES.items():
                    if any(v in prev_text_lower for v in vars_):
                        ctx.crop = c_id
                        break

            if not ctx.nutrient_or_fertilizer:
                for n_id, vars_ in NUTRIENT_FERTILIZER_ENTITIES.items():
                    if any(v in prev_text_lower for v in vars_):
                        ctx.nutrient_or_fertilizer = n_id
                        break

            if not ctx.disease_or_pest:
                for d_id, vars_ in DISEASE_PEST_ENTITIES.items():
                    if any(v in prev_text_lower for v in vars_):
                        ctx.disease_or_pest = d_id
                        break

            if not ctx.soil_type_or_ph:
                for s_id, vars_ in SOIL_ENTITIES.items():
                    if any(v in prev_text_lower for v in vars_):
                        ctx.soil_type_or_ph = s_id
                        break

            if not ctx.irrigation_type:
                for i_id, vars_ in IRRIGATION_ENTITIES.items():
                    if any(v in prev_text_lower for v in vars_):
                        ctx.irrigation_type = i_id
                        break

            if not ctx.practice:
                for p_id, vars_ in PRACTICE_ENTITIES.items():
                    if any(v in prev_text_lower for v in vars_):
                        ctx.practice = p_id
                        break

            if not ctx.location:
                for loc in LOCATION_LIST:
                    if loc in prev_text_lower or loc in prev_text:
                        ctx.location = loc
                        break

    return ctx


# ─── 3. Agricultural Domain Response Generators ───────────────────────────────

def generate_crop_knowledge_response(ctx: AgriculturalContext, query: str, lang: str) -> str:
    """Generate comprehensive agronomic crop selection and recommendation guidance."""
    is_rotation = ctx.practice == "crop_rotation" or "rotation" in query.lower() or "चक्र" in query or "फेरपालट" in query
    is_intercrop = ctx.practice == "intercropping" or "intercrop" in query.lower() or "मिश्रित" in query or "अंतरपीक" in query
    is_black = ctx.soil_type_or_ph == "black_soil" or "black" in query.lower() or "काली" in query or "काळी" in query or "ಕಪ್ಪು" in query
    is_sandy = ctx.soil_type_or_ph == "sandy_soil" or "sandy" in query.lower() or "बलुई" in query or "रेतीली" in query or "ಮರಳು" in query
    is_kharif = ctx.season == "kharif" or "kharif" in query.lower() or "खरीफ" in query or "पावसाळा" in query or "ಖಾರಿಫ್" in query
    is_rabi = ctx.season == "rabi" or "rabi" in query.lower() or "रबी" in query or "हिवाळा" in query or "ರಬಿ" in query

    if is_rotation:
        if lang == "hi":
            return (
                "### फसल चक्र (Crop Rotation) के वैज्ञानिक नियम और लाभ:\n\n"
                "• **सीधा उत्तर**: लगातार एक ही फसल उगाने से मिट्टी के पोषक तत्व खत्म हो जाते हैं और कीट-रोग का प्रकोप बढ़ जाता है। इसलिए अनाज के बाद हमेशा दलहनी फसल लगाएं।\n\n"
                "• **आदर्श फसल चक्र के उदाहरण**:\n"
                "  1. **धान – गेहूं – मूंग**: गर्मियों में 60 दिन की मूंग लगाने से मिट्टी को 30–40 किग्रा प्राकृतिक नाइट्रोजन मिलती है।\n"
                "  2. **मक्का – सरसों – चना**: कम पानी वाली परिस्थितियों के लिए सर्वोत्तम।\n"
                "  3. **कपास – गेहूं/चना**: काली मिट्टी के क्षेत्रों में मिट्टी की संरचना सुधारने के लिए।\n\n"
                "• **मुख्य सावधानियां**: गहरी जड़ वाली फसलों के बाद उथली जड़ वाली फसलें लगाएं। अधिक खाद चाहने वाली फसल के बाद कम खाद वाली फसल लें।\n\n"
                "• **CropSense AI टूल**: अपनी मिट्टी के NPK और जिले के अनुसार विशिष्ट फसल सुझाव के लिए **Crop Recommendation** टूल का उपयोग करें।"
            )
        elif lang == "kn":
            return (
                "### ಬೆಳೆ ಪರಿವರ್ತನೆ (Crop Rotation) ನಿಯಮಗಳು ಮತ್ತು ಪ್ರಯೋಜನಗಳು:\n\n"
                "• **ನೇರ ಉತ್ತರ**: ಸತತವಾಗಿ ಒಂದೇ ಬೆಳೆಯನ್ನು ಬೆಳೆಯುವುದರಿಂದ ಮಣ್ಣಿನ ಪೋಷಕಾಂಶಗಳು ಕ್ಷೀಣಿಸುತ್ತವೆ. ಆದ್ದರಿಂದ ಏಕದಳ ಧಾನ್ಯಗಳ ನಂತರ ದ್ವಿದಳ ಧಾನ್ಯಗಳನ್ನು ಬೆಳೆಯಬೇಕು.\n\n"
                "• **ಉತ್ತಮ ಬೆಳೆ ಪರಿವರ್ತನೆ ಉದಾಹರಣೆಗಳು**:\n"
                "  - ಭತ್ತ – ಗೋಧಿ – ಹೆಸರುಕಾಳು (ಗ್ರೀನ್ ಗ್ರಾಮ್).\n"
                "  - ಮೆಕ್ಕೆಜೋಳ – ಕಡಲೆ ಅಥವಾ ಸಾಸಿವೆ.\n\n"
                "• **ಮುನ್ನೆಚ್ಚರಿಕೆ**: ಆಳವಾದ ಬೇರಿನ ಬೆಳೆಗಳ ನಂತರ ಮೇಲ್ಮೈ ಬೇರಿನ ಬೆಳೆಗಳನ್ನು ಬೆಳೆಯಿರಿ.\n\n"
                "• **CropSense AI ಸಲಹೆ**: ವಿವರವಾದ ಬೆಳೆ ಶಿಫಾರಸಿಗಾಗಿ **Crop Recommendation** ಸಾಧನ ಬಳಸಿ."
            )
        elif lang == "mr":
            return (
                "### पिकांची फेरपालट (Crop Rotation) पद्धती आणि फायदे:\n\n"
                "• **थेट उत्तर**: एकाच जमिनीत सतत तेच पीक घेतल्यास जमिनीचा पोत खराब होतो आणि किडींचा प्रादुर्भाव वाढतो. तृणधान्यानंतर नेहमी कडधान्य पीक घ्यावे.\n\n"
                "• **उत्कृष्ट पीक फेरपालट चक्र**:\n"
                "  - भात – गहू – उन्हाळी मूग.\n"
                "  - कापूस – हरभरा/गहू.\n"
                "  - सोयाबीन – हरभरा.\n\n"
                "• **काळजी**: खोल मुळांच्या पिकांनंतर उथळ मुळांची पिके घ्यावीत.\n\n"
                "• **CropSense AI शिफारस**: आपल्या जिल्ह्यासाठी योग्य पीक निवडण्यासाठी **Crop Recommendation** टूल वापरा."
            )
        else:
            return (
                "### Scientific Principles and Benefits of Crop Rotation:\n\n"
                "• **Direct Answer**: Continuous monoculture exhausts uniform soil nutrient strata and compounds soil-borne pathogens. Always alternate exhaustive cereal crops with restorative leguminous crops.\n\n"
                "• **Recommended Rotation Sequences**:\n"
                "  1. **Rice – Wheat – Summer Green Gram (Moong)**: Incorporates 30–40 kg biological N/ha and breaks weed seed banks.\n"
                "  2. **Maize – Mustard – Chickpea**: Highly water-efficient for semi-arid zones.\n"
                "  3. **Cotton – Wheat/Chickpea**: Restores structural porosity in vertisols (black soils).\n\n"
                "• **Agronomic Guidelines**: Alternate deep-rooted taproot crops with shallow fibrous root systems; follow high-nutrient feeders with light feeders.\n\n"
                "• **CropSense Tool**: For localized seasonal crop feasibility, leverage the **Crop Recommendation** engine in the sidebar."
            )

    if is_black:
        if lang == "hi":
            return (
                "### काली मिट्टी (Black Soil / Regur) के लिए उपयुक्त फसलें:\n\n"
                "• **सीधा उत्तर**: काली मिट्टी में जल धारण क्षमता अधिक होती है और यह क्ले प्रधान होती है। यह **कपास, सोयाबीन, चना, गेहूं, ज्वार, और अरहर** के लिए सबसे उत्तम है।\n\n"
                "• **कारण**: इसमें चूना, मैग्नीशियम, कार्बोनेट और पोटाश प्रचुर मात्रा में होते हैं, जो इन फसलों की वृद्धि को गति देते हैं।\n\n"
                "• **मौसम अनुसार चयन**:\n"
                "  - खरीफ: कपास, सोयाबीन, अरहर (तूर), मक्का।\n"
                "  - रबी: गेहूं, चना (हरभरा), कुसुम (करडी), सरसों।\n\n"
                "• **सावधानी**: भारी बारिश में जलभराव की समस्या हो सकती है, इसलिए खेत में जल निकासी नालियां (Drainage) अवश्य बनाएं।\n\n"
                "• **CropSense टूल**: मिट्टी परीक्षण के NPK मान डालकर सटीक फसल चुनने हेतु **Crop Recommendation** टूल देखें।"
            )
        elif lang == "kn":
            return (
                "### ಕಪ್ಪು ಮಣ್ಣಿಗೆ ಸೂಕ್ತವಾದ ಬೆಳೆಗಳು:\n\n"
                "• **ನೇರ ಉತ್ತರ**: ಕಪ್ಪು ಮಣ್ಣು ತೇವಾಂಶ ಹಿಡಿದಿಟ್ಟುಕೊಳ್ಳುವ ಹೆಚ್ಚಿನ ಸಾಮರ್ಥ್ಯ ಹೊಂದಿದೆ. ಇದು **ಹತ್ತಿ, ಸೋಯಾಬೀನ್, ಕಡಲೆ, ಗೋಧಿ ಮತ್ತು ತೊಗರಿ** ಬೆಳೆಗಳಿಗೆ ಅತ್ಯಂತ ಸೂಕ್ತ.\n\n"
                "• **ಋತುಮಾನವಾರು ಬೆಳೆಗಳು**:\n"
                "  - ಖಾರಿಫ್: ಹತ್ತಿ, ಸೋಯಾಬೀನ್, ಜೋಳ, ತೊಗರಿ.\n"
                "  - ರಬಿ: ಗೋಧಿ, ಕಡಲೆ, ಸೂರ್ಯಕಾಂತಿ.\n\n"
                "• **ಮುನ್ನೆಚ್ಚರಿಕೆ**: ಹೆಚ್ಚುವರಿ ನೀರು ನಿಲ್ಲದಂತೆ ಕಾಲುವೆಗಳ ವ್ಯವಸ್ಥೆ ಮಾಡಿ.\n\n"
                "• **CropSense ಸಲಹೆ**: ನಿಖರ ಶಿಫಾರಸಿಗಾಗಿ **Crop Recommendation** ಸಾಧನ ಬಳಸಿ."
            )
        elif lang == "mr":
            return (
                "### काळ्या मातीसाठी (Black Soil) योग्य पिके:\n\n"
                "• **थेट उत्तर**: काळी माती ओलावा टिकवून ठेवण्यात उत्तम असते. ही जमीन **कापूस, सोयाबीन, हरभरा, तूर आणि गहू** पिकांसाठी अत्यंत फायदेशीर आहे.\n\n"
                "• **हंगामानुसार निवड**:\n"
                "  - खरीप: कापूस, सोयाबीन, तूर, मका.\n"
                "  - रब्बी: हरभरा, रब्बी ज्वारी, गहू, करडई.\n\n"
                "• **महत्त्वाची काळजी**: पावसाळ्यात पाणी साचू नये म्हणून योग्य निचऱ्याची व्यवस्था करा.\n\n"
                "• **CropSense शिफारस**: सविस्तर माहितीसाठी **Crop Recommendation** साधन वापरा."
            )
        else:
            return (
                "### Optimal Crop Selection for Black Soil (Vertisols):\n\n"
                "• **Direct Answer**: Black soils possess high clay content and exceptional moisture-retention capacity. Top suitable crops are **Cotton, Soybean, Chickpea (Gram), Wheat, Pigeon Pea (Arhar), and Sorghum (Jowar)**.\n\n"
                "• **Agronomic Reasons**: Rich in calcium, magnesium, carbonates, and potassium, providing sturdy stem development and prolonged moisture resilience.\n\n"
                "• **Season-Wise Feasibility**:\n"
                "  - **Kharif**: Cotton, Soybean, Pigeon pea, Maize.\n"
                "  - **Rabi**: Chickpea, Wheat, Safflower, Mustard.\n\n"
                "• **Crucial Precaution**: Poor internal drainage during extreme rains can cause root asphyxiation; implement broad-bed furrow (BBF) or ridge-and-furrow planting.\n\n"
                "• **CropSense ML Recommendation**: Use the **Crop Recommendation** module with your district's NPK parameters for predictive guidance."
            )

    # General season-based guidance
    if lang == "hi":
        return (
            "### अपनी जमीन और मौसम के अनुसार सही फसल का चयन:\n\n"
            "• **मौसम अनुसार उपयुक्त फसलें**:\n"
            "  - **खरीफ (मानसून - जून से अक्टूबर)**: धान, मक्का, कपास, सोयाबीन, मूंगफली, अरहर, बाजरा।\n"
            "  - **रबी (सर्दियों - अक्टूबर से मार्च)**: गेहूं, सरसों, चना, जौ, मसूर, मटर, आलू।\n"
            "  - **जायद (गर्मी - मार्च से जून)**: तरबूज, खरबूजा, खीरा, ककड़ी, भिंडी, मूंग, उड़द।\n\n"
            "• **मिट्टी अनुसार चयन**:\n"
            "  - **काली मिट्टी**: कपास, सोयाबीन, चना, गेहूं।\n"
            "  - **जलोढ़ दोमट मिट्टी**: धान, गेहूं, गन्ना, मक्का और सब्जियां।\n"
            "  - **बलुई / लाल मिट्टी**: मूंगफली, बाजरा, रागी और दलहन।\n\n"
            "• **CropSense AI टूल**: अपने जिले के ऐतिहासिक मौसम, वर्षा और मिट्टी के आधार पर डेटा-आधारित सिफारिश के लिए **Crop Recommendation** टूल पर जाएँ।"
        )
    elif lang == "kn":
        return (
            "### ಋತುಮಾನ ಮತ್ತು ಮಣ್ಣಿಗೆ ಸೂಕ್ತವಾದ ಬೆಳೆಗಳ ಆಯ್ಕೆ:\n\n"
            "• **ಋತುಮಾನ ಆಧಾರಿತ ಬೆಳೆಗಳು**:\n"
            "  - **ಖಾರಿಫ್ (ಮುಂಗಾರು)**: ಭತ್ತ, ಜೋಳ, ರಾಗಿ, ಹತ್ತಿ, ಸೋಯಾಬೀನ್, ಕಡಲೆಕಾಯಿ.\n"
            "  - **ರಬಿ (ಹಿಂಗಾರು)**: ಗೋಧಿ, ಕಡಲೆ, ಸಾಸಿವೆ, ಜೋಳ, ಸೂರ್ಯಕಾಂತಿ.\n"
            "  - **ಜೈದ್ (ಬೇಸಿಗೆ)**: ಕಲ್ಲಂಗಡಿ, ಸೌತೆಕಾಯಿ, ಹೆಸರುಕಾಳು, ತರಕಾರಿಗಳು.\n\n"
            "• **ಸಲಹೆ**: ನಿಮ್ಮ ಮಣ್ಣಿನ ಪೋಷಕಾಂಶಗಳು ಮತ್ತು ಹವಾಮಾನ ಡೇಟಾ ಆಧಾರಿತ ನಿಖರ ಶಿಫಾರಸಿಗಾಗಿ CropSense **Crop Recommendation** ಸಾಧನ ಬಳಸಿ."
        )
    elif lang == "mr":
        return (
            "### हंगाम आणि जमिनीनुसार योग्य पिकांची निवड:\n\n"
            "• **हंगामानुसार योग्य पिके**:\n"
            "  - **खरीप हंगाम (पावसाळा)**: भात, कापूस, सोयाबीन, मका, तूर, भुईमूग, बाजरी.\n"
            "  - **रब्बी हंगाम (हिवाळा)**: गहू, हरभरा, मोहरी, रब्बी ज्वारी, करडई.\n"
            "  - **उन्हाळी हंगाम**: टरबूज, काकडी, भेंडी, मूग, भाजीपाला.\n\n"
            "• **सल्ला**: जमिनीतील N-P-K आणि हवामानाच्या आधारे अचूक पीक शिफारसीसाठी **Crop Recommendation** साधन वापरा."
        )
    else:
        return (
            "### Agronomic Crop Selection Based on Season & Soil:\n\n"
            "• **Season-Wise Selections**:\n"
            "  - **Kharif (Monsoon / June–Oct)**: Rice, Cotton, Soybean, Maize, Groundnut, Pigeon Pea (Arhar), Pearl Millet (Bajra).\n"
            "  - **Rabi (Winter / Oct–March)**: Wheat, Mustard, Chickpea (Gram), Barley, Lentil, Potato.\n"
            "  - **Zaid (Summer / March–June)**: Watermelon, Cucumber, Okra (Bhindi), Green Gram (Moong), Fodder crops.\n\n"
            "• **Soil Suitability**:\n"
            "  - **Black Soils**: High water-retention; ideal for Cotton, Soybean, Chickpea, and Wheat.\n"
            "  - **Alluvial Soils**: Deep & fertile; optimal for Rice, Wheat, Sugarcane, Maize, and Vegetables.\n"
            "  - **Red / Sandy Loam**: Well-drained; suited for Groundnut, Pulses, Millets, and Oilseeds.\n\n"
            "• **Data-Driven Decision**: For localized inference accounting for your district's soil NPK, temperature, and historical rainfall, use the **Crop Recommendation** tool."
        )


def generate_disease_knowledge_response(ctx: AgriculturalContext, query: str, lang: str) -> str:
    """Generate detailed pathology, symptoms, causes, remedies, and prevention advice."""
    query_lower = query.lower()
    is_powdery = ctx.disease_or_pest == "powdery_mildew" or "powdery" in query_lower or "चूर्ण" in query or "बूरी" in query or "ಬೂದಿ" in query
    is_wilt = ctx.disease_or_pest == "wilting_root_rot" or "wilt" in query_lower or "rot" in query_lower or "सूख" in query or "मर" in query or "कुज" in query or "ಬಾಡು" in query
    is_leaf_curl = ctx.disease_or_pest == "leaf_curl" or "curl" in query_lower or "मुड़" in query or "चुरडा" in query or "ಮುದುಡು" in query
    is_sucking = ctx.disease_or_pest == "aphids_whitefly" or any(w in query_lower for w in ("aphid", "whitefly", "whiteflies", "jassid", "thrips", "sucking pest", "माहू", "सफेद मक्खी", "रस चूसक", "मावा", "पांढरी माशी", "ತುಡತುಡೆ", "ಬಿಳಿ ನೊಣ"))
    is_borer = ctx.disease_or_pest == "caterpillar_borer" or any(w in query_lower for w in ("stem borer", "caterpillar", "borer", "larva", "bollworm", "pink bollworm", "armyworm", "सुंडी", "इल्ली", "तना छेदक", "बोंडअळी", "खोडकीड", "अळी", "ಕಾಂಡ ಕೊರೆಯುವ ಹುಳು", "ಗುಲಾಬಿ ಕಾಯಿಕೊರಕ"))

    # 1. DEDICATED SUCKING PEST MANAGEMENT (APHIDS, WHITEFLIES, THRIPS)
    if is_sucking:
        crop_display = ctx.crop.capitalize() if ctx.crop else ("Crop" if lang == "en" else "पीक")
        if lang == "hi":
            return (
                f"### {crop_display} में रस चूसक कीट (माहू, सफेद मक्खी, थ्रिप्स) का समेकित प्रबंधन:\n\n"
                "• **सीधा उत्तर**: एफिड्स (माहू) और सफेद मक्खी पत्तियों की निचली सतह से रस चूसते हैं, जिससे पत्तियां मुड़कर पीली हो जाती हैं और चिपचिपा मधु (Honeydew) छोड़ते हैं जिससे काली फफूंद (Sooty mold) फैलती है।\n\n"
                "• **जैविक व भौतिक नियंत्रण (IPM)**:\n"
                "  1. **पीले व नीले चिपचिपे ट्रैप (Yellow/Blue Sticky Traps)**: खेत में 15–20 ट्रैप प्रति एकड़ लगाएं ताकि वयस्क कीट आकर्षित होकर चिपक जाएं।\n"
                "  2. **नीम तेल छिड़काव**: 5 मिली नीम का तेल (1500–3000 ppm) प्रति लीटर पानी में मिलाकर प्रारंभिक अवस्था में छिड़कें।\n\n"
                "• **रासायनिक उपचार (ईटीएल पार होने पर)**:\n"
                "  - इमिडाक्लोप्रिड 17.8% SL (0.5 मिली/ली) या एसिटामिप्रिड 20% SP (0.5 ग्राम/ली) का छिड़काव करें।\n\n"
                "• **सावधानी**: तेज धूप या कड़क दोपहर में छिड़काव न करें; हमेशा सुबह या शाम को छिड़कें ताकि मित्र कीट सुरक्षित रहें।\n"
                "• **CropSense AI टूल**: पत्ती पर कीटों की पुष्टि के लिए **Disease Detection** टूल में फोटो अपलोड करें।"
            )
        elif lang == "kn":
            return (
                f"### {crop_display} ರಸಹೀರುವ ಕೀಟಗಳು (ಗಿಡಹೇನು, ಬಿಳಿ ನೊಣ, ಥ್ರಿಪ್ಸ್) ನಿರ್ವಹಣೆ:\n\n"
                "• **ನೇರ ಉತ್ತರ**: ಈ ಕೀಟಗಳು ಎಲೆಯ ಕೆಳಭಾಗದಲ್ಲಿ ರಸವನ್ನು ಹೀರುವುದರಿಂದ ಎಲೆಗಳು ಹಳದಿಯಾಗಿ ಸುರುಟಿಕೊಳ್ಳುತ್ತವೆ.\n\n"
                "• **ಪರಿಹಾರ ಕ್ರಮಗಳು**:\n"
                "  1. **ಹಳದಿ ಜಿಗುಟು ಬಲೆಗಳು**: ಎಕರೆಗೆ 15–20 ಹಳದಿ ಬಲೆಗಳನ್ನು ಅಳವಡಿಸಿ.\n"
                "  2. **ಬೇವಿನ ಎಣ್ಣೆ**: ಪ್ರತಿ ಲೀಟರ್ ನೀರಿಗೆ 5 ಮಿ.ಲೀ ಬೇವಿನ ಎಣ್ಣೆ ಬೆರೆಸಿ ಸಿಂಪಡಿಸಿ.\n"
                "  3. **ರಾಸಾಯನಿಕ ನಿಯಂತ್ರಣ**: ಕೀಟ ಬಾಧೆ ಹೆಚ್ಚಿದ್ದರೆ ಇಮಿಡಾಕ್ಲೋಪ್ರಿಡ್ (0.5 ಮಿ.ಲೀ/ಲೀ) ಸಿಂಪಡಿಸಿ.\n\n"
                "• **CropSense ಸಲಹೆ**: ರೋಗ ಅಥವಾ ಕೀಟ ಪತ್ತೆಗಾಗಿ **Disease Detection** ಪುಟವನ್ನು ಬಳಸಿ."
            )
        elif lang == "mr":
            return (
                f"### {crop_display} पिकातील रसशोषक किडी (मावा, पांढरी माशी, तुडतुडे) एकात्मिक नियंत्रण:\n\n"
                "• **थेट उत्तर**: मावा आणि पांढरी माशी पानांच्या खालच्या बाजूने रस शोषून घेतात. यामुळे पाने पिवळी पडून आकसतात आणि चिकट द्रवामुळे काळी बुरशी (काजळी) वाढते.\n\n"
                "• **एकात्मिक कीड व्यवस्थापन (IPM)**:\n"
                "  1. **पिवळे चिकट सापळे**: एकरी १५ ते २० पिवळे चिकट सापळे पिकाच्या उंचीनुसार लावावेत.\n"
                "  2. **जैविक फवारणी**: निंबोळी अर्क ५% किंवा नीम तेल (५ मिली/लिटर) सुरुवातीला फवारावे.\n"
                "  3. **रासायनिक शिफारस (प्रादुर्भाव जास्त असल्यास)**: इमिडाक्लोप्रिड १७.८% SL (०.५ मिली/लिटर) किंवा ॲसिटामिप्रीड २०% SP (०.५ ग्रॅम/लिटर) फवारावे.\n\n"
                "• **काळजी**: कडक उन्हात फवारणी करू नका, मित्रकीटकांचे (लेडीबर्ड बीटल) संरक्षण करा.\n"
                "• **CropSense AI साधन**: किडीच्या अचूक निदानासाठी **Disease Detection** टूल वापरा."
            )
        else:
            return (
                f"### Integrated Pest Management (IPM) for Sucking Pests (Aphids, Whiteflies, Thrips) in {crop_display}:\n\n"
                "• **Direct Answer**: Aphids and whiteflies colonize abaxial foliar surfaces to drain phloem sap, inducing foliar curling, chlorosis, and transmitting geminiviruses while secreting honeydew that fuels sooty mold.\n\n"
                "• **Cultural & Mechanical Interventions**:\n"
                "  1. **Yellow & Blue Sticky Traps**: Erect 15–20 yellow sticky traps/acre (for whiteflies/aphids) and blue traps (for thrips) positioned 15 cm above canopy level.\n"
                "  2. **Botanical Spray**: Apply cold-pressed Neem Oil (1500 ppm @ 5 ml/L) with 1 ml liquid soap as an organic anti-feedant and ovicide.\n\n"
                "• **Targeted Chemical Remediation (Above ETL)**:\n"
                "  - Acetamiprid 20% SP (0.5 g/L) or Imidacloprid 17.8% SL (0.4–0.5 ml/L) targeting under-leaf canopies.\n\n"
                "• **Critical Safety Precaution**: Do not spray organophosphates during peak midday heat or active honeybee foraging.\n"
                "• **CropSense Tool**: Submit symptomatic foliage images to the **Disease Detection** module for neural network diagnosis."
            )

    # 2. DEDICATED CHEWING BORERS & BOLLWORMS (STEM BORER, PINK BOLLWORM, CATERPILLARS)
    if is_borer:
        crop_display = ctx.crop.capitalize() if ctx.crop else ("Crop" if lang == "en" else "पीक")
        if lang == "hi":
            return (
                f"### {crop_display} में तना छेदक व सुंडी (Stem Borer / Bollworm) का नियंत्रण:\n\n"
                "• **सीधा उत्तर**: तना छेदक या सुंडी (इल्ली) तने या फल/बोंड के अंदर घुसकर ऊतकों को खाती है, जिससे तना सूख जाता है (Dead Heart) और फल खराब हो जाते हैं।\n\n"
                "• **समेकित कीट प्रबंधन (IPM)**:\n"
                "  1. **फेरोमोन ट्रैप (Pheromone Traps)**: खेत में 5–8 फेरोमोन ट्रैप प्रति एकड़ लगाएं ताकि नर पतंगे पकड़े जा सकें और कीट की संख्या का पता चले।\n"
                "  2. **अंड परजीवी (Trichogramma)**: ट्राइकोग्रामा कार्ड (50,000 अंडे/हेक्टेयर) खेत में लगाएं जो सुंडी के अंडों को नष्ट करते हैं।\n"
                "  3. **जैविक कीटनाशक**: बीटी (Bacillus thuringiensis @ 2 ग्राम/ली) या एनपीवी का छिड़काव करें।\n\n"
                "• **रासायनिक नियंत्रण (आर्थिक क्षति स्तर पार होने पर)**:\n"
                "  - क्लोरेंट्रानिलिप्रोल 18.5% SC (0.3 मिली/लीटर) या कार्टाप हाइड्रोक्लोराइड का छिड़काव करें।\n\n"
                "• **CropSense AI टूल**: कीट व रोग की सटीक पहचान के लिए **Disease Detection** टूल का प्रयोग करें।"
            )
        elif lang == "kn":
            return (
                f"### {crop_display} ಕಾಂಡ ಕೊರೆಯುವ ಹುಳು ಮತ್ತು ಕಾಯಿಕೊರಕ (Borer / Bollworm) ನಿಯಂತ್ರಣ:\n\n"
                "• **ನೇರ ಉತ್ತರ**: ಹುಳುಗಳು ಕಾಂಡ ಅಥವಾ ಕಾಯಿಯ ಒಳಗೆ ಸೇರಿಕೊಂಡು ತಿನ್ನುವುದರಿಂದ ಗಿಡದ ಸುಳಿ ಒಣಗುತ್ತದೆ (Dead Heart).\n\n"
                "• **ನಿರ್ವಹಣೆ ಕ್ರಮಗಳು**:\n"
                "  1. **ಫೆರಮೋನ್ ಬಲೆಗಳು**: ಎಕರೆಗೆ 5–8 ಮೋಹಕ ಬಲೆಗಳನ್ನು ಅಳವಡಿಸಿ.\n"
                "  2. **ಜೈವಿಕ ನಿಯಂತ್ರಣ**: ಬೇವಿನ ಎಣ್ಣೆ ಅಥವಾ ಬಿಟಿ (Bt @ 2 ಗ್ರಾಂ/ಲೀ) ಸಿಂಪಡಿಸಿ.\n"
                "  3. **ರಾಸಾಯನಿಕ ನಿಯಂತ್ರಣ**: ಕ್ಲೋರಾಂಟ್ರಾನಿಲಿಪ್ರೋಲ್ (0.3 ಮಿ.ಲೀ/ಲೀ) ಸಿಂಪಡಿಸಿ.\n\n"
                "• **CropSense ಸಲಹೆ**: ನಿಖರ ಮಾಹಿತಿಗೆ **Disease Detection** ಬಳಸಿ."
            )
        elif lang == "mr":
            return (
                f"### {crop_display} पिकातील खोडकीड व बोंडअळी/अळी (Borers & Caterpillars) एकात्मिक नियंत्रण:\n\n"
                "• **थेट उत्तर**: खोडकिडीची किंवा बोंडअळीची अळी तडजोड करून खोडात/फळात शिरते आणि आतील भाग पोखरून खाते, ज्यामुळे झाडाचा गाभा वाळतो (डेड हार्ट) किंवा फळे गळतात.\n\n"
                "• **एकात्मिक नियंत्रण उपाय (IPM)**:\n"
                "  1. **कामगंध सापळे (Pheromone Traps)**: एकरी ५ ते ७ कामगंध सापळे पतंग आकर्षित करण्यासाठी शेतात लावावेत.\n"
                "  2. **जैविक पर्याय**: ट्रायकोकार्डचा वापर करावा किंवा बीटी (Bacillus thuringiensis @ २ ग्रॅम/लिटर) फवारावे.\n"
                "  3. **रासायनिक शिफारस**: प्रादुर्भाव आर्थिक नुकसान पातळीच्या (ETL) वर गेल्यास क्लोरँट्रानिलीप्रोल १८.५% SC (०.३ मिली/लिटर) किंवा स्पिनोसॅड फवारावे.\n\n"
                "• **खबरदारी**: किडींचा प्रादुर्भाव सुरुवातीलाच रोखण्यासाठी शेतातील कीडग्रस्त फांद्या/फळे काढून नष्ट करावीत.\n"
                "• **CropSense AI साधन**: अचूक निदानासाठी **Disease Detection** टूल वापरा."
            )
        else:
            return (
                f"### Integrated Management of Lepidopteran Borers & Bollworms in {crop_display}:\n\n"
                "• **Direct Answer**: Larvae bore internally into vascular pith and reproductive tissues, producing vegetative terminal dieback ('dead hearts'), chaffy earheads, or hollowed fruit/boll structures.\n\n"
                "• **Agro-Ecological Field Interventions (IPM)**:\n"
                "  1. **Pheromone Monitoring**: Install 5–8 sex pheromone lure traps per acre to pinpoint peak adult moth flights and schedule biological intervention.\n"
                "  2. **Egg Parasitoid Inundation**: Release *Trichogramma* cards (50,000 parasitized eggs/ha) at 7–10 day intervals upon detecting initial oviposition.\n"
                "  3. **Targeted Biologicals**: Spray *Bacillus thuringiensis* (Bt @ 2 g/L) or Neem Extract (AZA 10,000 ppm @ 2 ml/L) targeting early 1st–2nd instar larvae.\n\n"
                "• **Chemical Management (Exceeding Economic Threshold Level)**:\n"
                "  - Chlorantraniliprole 18.5% SC (Coragen @ 0.3 ml/L) or Flubendiamide 39.35% SC (0.2 ml/L).\n\n"
                "• **CropSense AI Tool**: Upload high-resolution insect or damage images to the **Disease Detection** tool for computer-vision validation."
            )

    if is_powdery:
        if lang == "hi":
            return (
                "### पाउडरी मिल्ड्यू (छाछ्या / सफेद चूर्ण रोग) के लक्षण और उपचार:\n\n"
                "• **सीधा उत्तर**: पत्तियों और तनों पर सफेद पाउडर जैसा चूर्ण जमना फफूंद (Fungus) का संक्रमण है। यह मटर, भिंडी, मिर्च, लौकी और अंगूर में आम है।\n\n"
                "• **मुख्य कारण**: दिन में गर्म और रात में ठंडे मौसम के साथ उच्च आर्द्रता होने पर यह फफूंद तेजी से फैलती है।\n\n"
                "• **नियंत्रण और उपचार**:\n"
                "  1. **घुलनशील सल्फर (Wettable Sulphur 80% WP)**: 2.5–3 ग्राम प्रति लीटर पानी में घोलकर छिड़काव करें।\n"
                "  2. **जैविक उपचार**: 5 मिली नीम का तेल प्रति लीटर पानी में मिलाकर प्रारंभिक अवस्था में छिड़कें।\n\n"
                "• **सावधानी**: तेज धूप में दोपहर के समय सल्फर का छिड़काव न करें, इससे पत्तियां झुलस सकती हैं।\n\n"
                "• **CropSense AI टूल**: पत्ती की तस्वीर खींचकर पुष्टि के लिए **Disease Detection** टूल में अपलोड करें।"
            )
        elif lang == "kn":
            return (
                "### ಬೂದಿ ರೋಗ (Powdery Mildew) ಲಕ್ಷಣಗಳು ಮತ್ತು ಚಿಕಿತ್ಸೆ:\n\n"
                "• **ನೇರ ಉತ್ತರ**: ಎಲೆಗಳ ಮೇಲೆ ಬಿಳಿ ಬೂದಿಯಂತಹ ಪದರ ಕಾಣಿಸಿಕೊಳ್ಳುವುದು ಶಿಲೀಂಧ್ರ ರೋಗದ ಲಕ್ಷಣವಾಗಿದೆ.\n\n"
                "• **ಚಿಕಿತ್ಸೆ**:\n"
                "  - ಕರಗುವ ಗಂಧಕ (Wettable Sulphur 80% WP) 2.5–3 ಗ್ರಾಂ ಪ್ರತಿ ಲೀಟರ್ ನೀರಿಗೆ ಬೆರೆಸಿ ಸಿಂಪಡಿಸಿ.\n"
                "  - ಪ್ರಾರಂಭಿಕ ಹಂತದಲ್ಲಿ ಬೇವಿನ ಎಣ್ಣೆ ಸಿಂಪಡಿಸಿ.\n\n"
                "• **CropSense ಸಲಹೆ**: ನಿಖರ ರೋಗ ಪತ್ತೆಗಾಗಿ **Disease Detection** ಉಪಕರಣಕ್ಕೆ ಫೋಟೋ ಅಪ್‌ಲೋಡ್ ಮಾಡಿ."
            )
        elif lang == "mr":
            return (
                "### भुरी रोग (Powdery Mildew) लक्षणे व उपाय:\n\n"
                "• **थेट उत्तर**: पानांवर पांढऱ्या पावडरसारखा थर साचणे हे बुरशीजन्य भुरी रोगाचे लक्षण आहे.\n\n"
                "• **उपाययोजना**:\n"
                "  - पाण्यात विरघळणारे गंधक (Wettable Sulphur 80% WP) २.५ ते ३ ग्रॅम प्रति लिटर पाण्यात मिसळून फवारावे.\n"
                "  - जैविक नियंत्रणासाठी ५ मिली कडुलಿंबाचे तेल फवारावे.\n\n"
                "• **काळजी**: दुपारच्या कडक उन्हात गंधकाची फवारणी करू नका.\n\n"
                "• **CropSense AI साधन**: अचूक निदानासाठी **Disease Detection** टूलवर पानांचा फोटो अपलोड करा."
            )
        else:
            return (
                "### Powdery Mildew (*Erysiphe / Leveillula* spp.) Diagnosis & Management:\n\n"
                "• **Direct Answer**: Superficial white talcum powder-like fungal patches on upper leaf surfaces and succulent stems.\n\n"
                "• **Primary Causes**: Warm, dry days alternated with cool, humid nights create ideal microclimates for spore germination without requiring free water.\n\n"
                "• **Actionable Control Measures**:\n"
                "  1. **Wettable Sulphur 80% WP**: Spray at 2.5–3.0 g/litre of water at the first sign of white spots.\n"
                "  2. **Systemic Fungicides (Severe)**: Hexaconazole 5% EC (1 ml/L) or Dinocap 48% EC (1 ml/L).\n"
                "  3. **Organic/Preventive**: 5 ml/L cold-pressed Neem oil (1500 ppm) with a mild surfactant.\n\n"
                "• **Precaution**: Avoid sulfur applications when temperatures exceed 32°C to prevent foliar phytotoxicity.\n\n"
                "• **CropSense ML Verification**: Upload an image to the **Disease Detection** module for convolutional neural network classification."
            )

    if is_wilt:
        if lang == "hi":
            return (
                "### उकटा / विल्ट (Wilting & Root Rot) रोग के कारण और समाधान:\n\n"
                "• **सीधा उत्तर**: पौधों का अचानक सूखना और मुरझाना फ्यूजेरियम (Fusarium) फफूंद या जीवाणु के कारण होता है, जो तने की जल नलिकाओं को जाम कर देता है।\n\n"
                "• **पहचान**: तने को नीचे से चीर कर देखें, अंदर की नसें भूरी या काली दिखाई देंगी।\n\n"
                "• **उपचार और रोकथाम**:\n"
                "  1. **ट्राइकोडर्मा (Trichoderma viride)**: 2 किग्रा ट्राइकोडर्मा को 50 किग्रा गोबर खाद में मिलाकर बुवाई से पहले खेत में डालें।\n"
                "  2. **जल निकासी**: खेत में पानी न रुकने दें। जलभराव से जड़ सड़न तेजी से फैलती है।\n"
                "  3. **ड्रेंचिंग**: प्रभावित पौधों के पास कॉपर ऑक्सीक्लोराइड (3 ग्राम/ली) का घोल जड़ों में डालें।\n\n"
                "• **CropSense AI टूल**: स्पष्ट पहचान के लिए **Disease Detection** टूल का प्रयोग करें।"
            )
        elif lang == "kn":
            return (
                "### ಬಾಡು ರೋಗ / ಬೇರು ಕೊಳೆತ (Wilt & Root Rot) ಲಕ್ಷಣಗಳು:\n\n"
                "• **ನೇರ ಉತ್ತರ**: ಗಿಡಗಳು ಹಠಾತ್ ಒಣಗಿ ಬಾಡುವುದು ಶಿಲೀಂಧ್ರದಿಂದ ಉಂಟಾಗುತ್ತದೆ. ಇದು ನೀರಿನ ನಾಳಗಳನ್ನು ಮುಚ್ಚಿ ಗಿಡವನ್ನು ಒಣಗಿಸುತ್ತದೆ.\n\n"
                "• **ಪರಿಹಾರ**:\n"
                "  - ಟ್ರೈಕೋಡರ್ಮಾ ಜೈವಿಕ ಶಿಲೀಂಧ್ರನಾಶಕವನ್ನು ಕೊಟ್ಟಿಗೆ ಗೊಬ್ಬರದೊಂದಿಗೆ ಬೆರೆಸಿ ಮಣ್ಣಿಗೆ ನೀಡಿ.\n"
                "  - ಮಣ್ಣಿನಲ್ಲಿ ನೀರು ನಿಲ್ಲದಂತೆ ನೋಡಿಕೊಳ್ಳಿ.\n\n"
                "• **CropSense ಸಲಹೆ**: ರೋಗ ಪತ್ತೆಗಾಗಿ **Disease Detection** ಬಳಸಿ."
            )
        elif lang == "mr":
            return (
                "### मर रोग आणि मूळकुज (Wilt & Root Rot) व्यवस्थापन:\n\n"
                "• **थेट उत्तर**: झाड अचानक सुकणे किंवा पिवळे पडून वाळणे हे फ्युझारियम बुरशीमुळे होते, ज्यामुळे झाडाच्या जलवाहिन्या बंद होतात.\n\n"
                "• **उपाययोजना**:\n"
                "  - पेरणीपूर्वी ट्रायकोडर्मा विरिडी (२ किलो प्रति ५० किलो शेणखत) जमिनीत मिसळा.\n"
                "  - पाण्याचा निचरा योग्य ठेवा, पाणी साचू देऊ नका.\n"
                "  - कॉपर ऑक्सिक्लोराईड (३ ग्रॅम/लिटर) मुळांशी आळवणी (Drenching) करा.\n\n"
                "• **CropSense साधन**: पानांचा फोटो **Disease Detection** साधनावर अपलोड करा."
            )
        else:
            return (
                "### Vascular Wilt & Root Rot (*Fusarium / Rhizoctonia*) Diagnosis:\n\n"
                "• **Direct Answer**: Sudden flaccidity, drooping foliage, and vascular browning without immediate defoliation, caused by soil-borne fungal occlusions in xylem vessels.\n\n"
                "• **Field Confirmation**: Split the lower stem longitudinal axis: dark brown to black vascular discoloration confirms vascular wilt.\n\n"
                "• **Actionable Remediation**:\n"
                "  1. **Biological Inoculation**: Incorporate *Trichoderma harzianum* or *viride* (2.5 kg enriched in 100 kg FYM/ha) during land preparation.\n"
                "  2. **Root Zone Drenching**: Drench affected patches with Copper Oxychloride 50% WP (3.0 g/L) or Carbendazim (1 g/L).\n"
                "  3. **Drainage**: Aerate waterlogged soils immediately to halt anaerobic fungal proliferation.\n\n"
                "• **CropSense Tool**: Test symptomatic leaves using the **Disease Detection** tool for image-based ML evaluation."
            )

    # General / Yellow leaves pathology response
    crop_display = ctx.crop.capitalize() if ctx.crop else "crops"
    if lang == "hi":
        return (
            f"### {crop_display} की पत्तियों पर रोग व पीलापन के मुख्य कारण और समाधान:\n\n"
            "पत्तियों पर धब्बे और पीलापन (Chlorosis) 4 अलग-अलग कारणों से हो सकता है:\n\n"
            "1. **फफूंद रोग (Fungal Blight / Spots)**:\n"
            "   - भूरे या काले छल्लेदार धब्बे अगेती/पिछेती झुलसा (Early/Late Blight) का संकेत हैं। मैनकोजेब (2.5 ग्राम/ली) या कॉपर ऑक्सीक्लोराइड का छिड़काव करें।\n\n"
            "2. **पोषक तत्वों की कमी**:\n"
            "   - निचली पत्तियां पीली होना: नाइट्रोजन की कमी।\n"
            "   - ऊपरी नई पत्तियां पीली और नसें हरी: आयरन या जिंक की कमी।\n\n"
            "3. **रस चूसक कीट (Sucking Pests)**:\n"
            "   - सफेद मक्खी या एफिड्स पत्तियों के नीचे रस चूसते हैं जिससे पत्तियां मुड़कर पीली हो जाती हैं। नीम का तेल (5 मिली/ली) छिड़कें।\n\n"
            "4. **अधिक पानी व जलभराव**: जड़ों में ऑक्सीजन न मिलने से पत्तियां पीली पड़ जाती हैं।\n\n"
            "• **CropSense AI टूल**: सटीक पहचान के लिए कृपया प्रभावित पत्ती की साफ़ तस्वीर **Disease Detection** टूल में अपलोड करें।"
        )
    elif lang == "kn":
        return (
            f"### {crop_display} ಎಲೆಗಳ ರೋಗ ಮತ್ತು ಹಳದಿಯಾಗುವಿಕೆಗೆ ಪರಿಹಾರ:\n\n"
            "1. **ಶಿಲೀಂಧ್ರ ರೋಗಗಳು**: ಕಂದು ಅಥವಾ ಕಪ್ಪು ಚುಕ್ಕೆಗಳಿದ್ದರೆ ಮ್ಯಾಂಕೋಜೆಬ್ (2.5 ಗ್ರಾಂ/ಲೀ) ಸಿಂಪಡಿಸಿ.\n"
            "2. **ಪೋಷಕಾಂಶಗಳ ಕೊರತೆ**: ಸಾರಜನಕ ಅಥವಾ ಸತುವಿನ ಕೊರತೆಯಿಂದ ಎಲೆಗಳು ಹಳದಿಯಾಗುತ್ತವೆ.\n"
            "3. **ರಸಹೀರುವ ಕೀಟಗಳು**: ಬಿಳಿ ನೊಣ ಅಥವಾ ಪರೋಪಜೀವಿಗಳಿಗೆ ಬೇವಿನ ಎಣ್ಣೆ ಸಿಂಪಡಿಸಿ.\n"
            "4. **ಹೆಚ್ಚುವರಿ ನೀರು**: ಜಮೀನಿನಲ್ಲಿ ನೀರು ನಿಲ್ಲದಂತೆ ಕಾಲುವೆಗಳನ್ನು ಮಾಡಿ.\n\n"
            "• **CropSense ಸಲಹೆ**: ನಿಖರ ಪತ್ತೆಗಾಗಿ **Disease Detection** ಸಾಧನ ಬಳಸಿ."
        )
    elif lang == "mr":
        return (
            f"### {crop_display} पानांवरील रोग आणि पिवळेपणावरील उपाय:\n\n"
            "1. **बुरशीजन्य करपा (Blight)**: पानांवर तपकिरी किंवा काळे डाग असल्यास मॅनकोझेब (२.५ ग्रॅम/लिटर) फवारावे.\n"
            "2. **अन्नद्रव्यांची कमतरता**: नायट्रोजन किंवा सूक्ष्म अन्नद्रव्यांच्या कमतरतेमुळे पाने पिवळी पडतात.\n"
            "3. **रसशोषक किडी**: पांढरी माशी किंवा मावा किडींसाठी निंबोळी अर्क (५ मिली/लिटर) फवारावा.\n"
            "4. **पाण्याचा निचरा**: जमिनीत पाणी साचून राहिल्यास मुळे सडतात.\n\n"
            "• **CropSense AI साधन**: अचूक निदानासाठी **Disease Detection** साधनावर फोटो अपलोड करा."
        )
    else:
        return (
            f"### Diagnostic Guide for Leaf Spots & Yellowing on {crop_display}:\n\n"
            "Foliar yellowing (chlorosis) and lesions manifest from 4 primary agronomic vectors:\n\n"
            "1. **Fungal Blights & Leaf Spots** (*Alternaria / Cercospora*):\n"
            "   - Concentric dark brown target-like spots with chlorotic haloes. Spray Mancozeb 75% WP (2.5 g/L) or Azoxystrobin + Difenoconazole (1 ml/L).\n\n"
            "2. **Nutritional Deficiencies**:\n"
            "   - Lower older foliage yellowing: Nitrogen deficit.\n"
            "   - Upper interveinal chlorosis (veins green): Iron or Zinc deficiency.\n\n"
            "3. **Sucking Insect Vectors** (Whiteflies / Aphids / Thrips):\n"
            "   - Feeding damage distorts lamina and transmits viral leaf curl. Apply 5 ml/L cold-pressed Neem oil or Acetamiprid 20% SP (0.5 g/L).\n\n"
            "4. **Watering Issues & Poor Drainage (Over-watering)**:\n"
            "   - Saturated root zones throttle oxygen and nutrient uptake, producing limp yellow foliage. Improve field drainage.\n\n"
            "• **CropSense ML Verification**: Upload an image to the **Disease Detection** tool for immediate convolutional classification."
        )


def generate_irrigation_knowledge_response(ctx: AgriculturalContext, query: str, lang: str) -> str:
    """Generate detailed irrigation scheduling, water requirements, and method guidance."""
    is_drip = ctx.irrigation_type == "drip" or "drip" in query.lower() or "ड्रिप" in query or "ठिबक" in query or "ಹನಿ" in query
    is_wheat_cri = "cri" in query.lower() or "crown root" in query.lower() or "ताज" in query or "गहू" in query or "wheat" in query.lower()
    is_rice = ctx.crop == "rice" or "rice" in query.lower() or "धान" in query or "भात" in query or "ಭತ್ತ" in query

    if is_drip:
        if lang == "hi":
            return (
                "### ड्रिप सिंचाई (Drip Irrigation) के लाभ और संचालन दिशानिर्देश:\n\n"
                "• **सीधा उत्तर**: ड्रिप सिंचाई फसलों की जड़ों तक बूंद-बूंद पानी और घुलनशील खाद पहुँचाने की सबसे दक्ष तकनीक है। इससे **40% से 60% पानी की बचत** होती है और उपज में 20–30% की वृद्धि होती है।\n\n"
                "• **मुख्य फायदे**:\n"
                "  1. खरपतवार कम उगते हैं क्योंकि केवल पौधे की जड़ के पास नमी रहती है।\n"
                "  2. **फर्टिगेशन (Fertigation)**: पानी के साथ 100% जल-घुलनशील खाद (जैसे NPK 19:19:19) सीधे जड़ों में दी जा सकती है।\n"
                "  3. ऊबड़-खाबड़ जमीन और कम पानी वाले क्षेत्रों के लिए आदर्श।\n\n"
                "• **रखरखाव के नियम**: लेटरल पाइप और ड्रिपर्स में काई या नमक जमने से रोकने के लिए हर 2–3 महीने में एसिड ट्रीटमेंट (Hydrochloric acid) या फ्लशिंग करें।\n\n"
                "• **CropSense AI टूल**: मौसम व नमी के अनुसार आज पानी देने का निर्णय लेने के लिए **Smart Irrigation** टूल का उपयोग करें।"
            )
        elif lang == "kn":
            return (
                "### ಹನಿ ನೀರಾವರಿ (Drip Irrigation) ಪ್ರಯೋಜನಗಳು ಮತ್ತು ಬಳಕೆ:\n\n"
                "• **ನೇರ ಉತ್ತರ**: ಹನಿ ನೀರಾವರಿಯಿಂದ **40% ರಿಂದ 60% ರಷ್ಟು ನೀರಿನ ಉಳಿತಾಯ**ವಾಗುತ್ತದೆ ಮತ್ತು ಇಳುವರಿ ಶೇ. 20-30 ರಷ್ಟು ಹೆಚ್ಚುತ್ತದೆ.\n\n"
                "• **ಪ್ರಮುಖ ಅನುಕೂಲಗಳು**:\n"
                "  - ಕಳೆಗಳ ಬೆಳವಣಿಗೆ ಕಡಿಮೆಯಾಗುತ್ತದೆ.\n"
                "  - ನೀರಿನೊಂದಿಗೆ ರಸಗೊಬ್ಬರವನ್ನು (Fertigation) ನೇರವಾಗಿ ಬೇರಿಗೆ ನೀಡಬಹುದು.\n\n"
                "• **ನಿರ್ವಹಣೆ**: ಡ್ರಿಪ್ ಪೈಪ್‌ಗಳು ಕಟ್ಟಿಕೊಳ್ಳದಂತೆ ನಿಯಮಿತವಾಗಿ ಫ್ಲಶ್ ಮಾಡಿ.\n\n"
                "• **CropSense ಸಲಹೆ**: ಇಂದಿನ ಹವಾಮಾನ ಆಧಾರಿತ ನಿರ್ಧಾರಕ್ಕೆ **Smart Irrigation** ಸಾಧನ ಬಳಸಿ."
            )
        elif lang == "mr":
            return (
                "### ठिबक सिंचन (Drip Irrigation) पद्धतीचे फायदे व व्यवस्थापन:\n\n"
                "• **थेट उत्तर**: ठिबक सिंचनामुळे **४० ते ६० टक्के पाण्याची बचत** होते आणि पिकाच्या उत्पादनात २० ते ३० टक्के वाढ होते.\n\n"
                "• **महत्त्वाचे फायदे**:\n"
                "  1. पाण्यासोबत विद्राव्य खते (Fertigation) थेट मुळांपर्यंत पोहोचतात.\n"
                "  2. तणांचा प्रादुर्भाव कमी होतो.\n"
                "  3. चढ-उताराच्या जमिनीसाठी अत्यंत उपयुक्त.\n\n"
                "• **देखभाल**: ड्रिपर्स चोकअप होऊ नये म्हणून वेळोवेळी फ्लशिंग किंवा ॲसिड ट्रीटमेंट करा.\n\n"
                "• **CropSense AI साधन**: अचूक पाण्याच्या अंदाजासाठी **Smart Irrigation** टूल वापरा."
            )
        else:
            return (
                "### Drip Irrigation Agronomic Framework & Best Practices:\n\n"
                "• **Direct Answer**: Micro-irrigation delivers water and nutrients directly to active root zones with 90–95% water-use efficiency, achieving **40–60% water savings** and 20–30% higher yields.\n\n"
                "• **Agronomic Benefits**:\n"
                "  1. **Precise Fertigation**: Delivers 100% water-soluble fertilizers (NPK 19:19:19, Urea) with zero leaching.\n"
                "  2. **Weed Suppression**: Inter-row dry zones restrict weed germination.\n"
                "  3. **Salinity Mitigation**: Maintains consistent osmotic potential in root zones.\n\n"
                "• **Maintenance Protocol**: Flush sub-mains fortnightly; apply periodic acid treatments (dilute HCl or phosphoric acid to pH 4.0) to clear carbonate/algal emitter clogging.\n\n"
                "• **CropSense Tool**: Evaluate daily crop evapotranspiration and watering triggers with the **Smart Irrigation** module."
            )

    # General / CRI / Weather-aware irrigation advice
    if lang == "hi":
        return (
            "### आज सिंचाई करने का निर्णय कैसे लें?\n\n"
            "सिंचाई करने से पहले इन 4 महत्वपूर्ण बातों की जांच करें:\n\n"
            "1. **मौसम का पूर्वानुमान देखें**:\n"
            "   - यदि अगले 24 से 48 घंटों में बारिश की संभावना है, तो सिंचाई तुरंत टाल दें। बारिश के बाद सिंचाई करने से खेत में जलभराव हो सकता है और जड़ें सड़ सकती हैं।\n\n"
            "2. **मिट्टी की नमी की जांच (Feel Test)**:\n"
            "   - खेत में 10–15 सेमी की गहराई से मिट्टी हाथ में लेकर लड्डू बनाएं। यदि मिट्टी बंध जाती है और हाथ में नमी लगती है, तो सिंचाई की आवश्यकता नहीं है। यदि भुरभुरी होकर बिखर जाए, तो पानी दें।\n\n"
            "3. **फसल की संवेदनशील अवस्था (Critical Growth Stage)**:\n"
            "   - गेहूं में: ताज जड़ निकलने (CRI स्टेज - 21 दिन) और बालियां बनते समय पानी सबसे आवश्यक है।\n"
            "   - धान में: कल्ले फूटते और फूल आते समय नमी बनी रहनी चाहिए।\n\n"
            "4. **सिंचाई का समय**: धूप में दोपहर के समय पानी देने से बचें। हमेशा सुबह या शाम को सिंचाई करें ताकि पानी का वाष्पीकरण कम हो।\n\n"
            "• **CropSense AI टूल**: स्थानीय मौसम और मिट्टी नमी के आधार पर सटीक निर्णय के लिए **Smart Irrigation** टूल का प्रयोग करें।"
        )
    elif lang == "kn":
        return (
            "### ಇಂದು ಬೆಳೆಗೆ ನೀರಾವರಿ ಮಾಡಬೇಕೆ ಎಂದು ನಿರ್ಧರಿಸುವುದು ಹೇಗೆ?\n\n"
            "1. **ಹವಾಮಾನ ಮುನ್ಸೂಚನೆ ಪರಿಶೀಲಿಸಿ**: ಮುಂದಿನ 24–48 ಗಂಟೆಗಳಲ್ಲಿ ಮಳೆಯ ಮುನ್ಸೂಚನೆ ಇದ್ದರೆ ನೀರಾವರಿ ಮಾಡಬೇಡಿ.\n"
            "2. **ಮಣ್ಣಿನ ತೇವಾಂಶ ಪರೀಕ್ಷೆ**: 10-15 ಸೆಂ.ಮೀ ಆಳದ ಮಣ್ಣನ್ನು ಕೈಯಲ್ಲಿ ಉಂಡೆ ಕಟ್ಟಿ ನೋಡಿ, ಉಂಡೆಯಾದರೆ ತೇವಾಂಶವಿದೆ ಎಂದರ್ಥ.\n"
            "3. **ಬೆಳೆಯ ಹಂತ**: ಹೂವಾಡುವ ಹಂತ ಮತ್ತು ಕಾಳು ಕಟ್ಟುವ ಹಂತಗಳಲ್ಲಿ ನೀರಿನ ಕೊರತೆಯಾಗದಂತೆ ನೋಡಿಕೊಳ್ಳಿ.\n"
            "4. **ಸಮಯ**: ಮುಂಜಾನೆ ಅಥವಾ ಸಂಜೆಯ ಸಮಯದಲ್ಲಿ ನೀರು ಹಾಯಿಸುವುದು ಉತ್ತಮ.\n\n"
            "• **CropSense ಸಲಹೆ**: ಲೈವ್ ಹವಾಮಾನ ಮತ್ತು ತೇವಾಂಶ ಆಧಾರಿತ ಲೆಕ್ಕಾಚಾರಕ್ಕಾಗಿ CropSense **Smart Irrigation** ಸಾಧನ ಬಳಸಿ."
        )
    elif lang == "mr":
        return (
            "### आज शेताला पाणी द्यावे की नाही हे कसे ठरवाल?\n\n"
            "1. **हवामानाचा अंदाज तपासा**: पुढील २४ ते ४८ तासांत पावसाची शक्यता असल्यास पाणी देणे टाळा.\n"
            "2. **जमिनीतील ओलावा तपासा**: जमिनीतून १०-१५ सेंमी खोलीवरील माती हातात घेऊन लाडू बांधून पहा. मातीचा लाडू सहज तुटत नसेल तर पाणी देण्याची गरज नाही.\n"
            "3. **पिकाची संवेदनशील अवस्था**: फुलोरा व दाणे भरण्याच्या काळात पिकाला पाण्याची सर्वाधिक गरज असते.\n"
            "4. **वेळ**: पाणी नेहमी सकाळी किंवा संध्याकाळी द्यावे, जेणेकरून बाष्पीभवन कमी होईल.\n\n"
            "• **CropSense AI साधन**: अचूक सल्ल्यासाठी CropSense **Smart Irrigation** साधनाची मदत घ्या."
        )
    else:
        return (
            "### Decision Framework: Should You Irrigate Today?\n\n"
            "Evaluate these 4 agronomic factors before opening irrigation valves:\n\n"
            "1. **Weather Forecast & Rain Probability**:\n"
            "   - Postpone irrigation if rainfall (>5 mm) is expected within the next 24–48 hours. Irrigating right before rainfall causes waterlogging and nutrient leaching.\n\n"
            "2. **Soil Moisture Feel Test**:\n"
            "   - Sample soil from the active root zone (10–15 cm depth). Squeeze firmly into a ball: if it holds shape and leaves moisture on your palm, delay irrigation; if it crumbles easily, irrigate immediately.\n\n"
            "3. **Critical Growth Stage**:\n"
            "   - Water stress during crown root initiation (CRI) or flowering in wheat, or panicle initiation in rice, causes permanent yield loss. Prioritize these stages.\n\n"
            "4. **Diurnal Timing**:\n"
            "   - Schedule irrigation during early morning or late evening to minimize evaporative losses and fungal leaf humidity.\n\n"
            "• **CropSense Module**: Use the **Smart Irrigation** module to compute an automated recommendation based on local live weather and crop growth stage."
        )


def generate_soil_knowledge_response(ctx: AgriculturalContext, query: str, lang: str) -> str:
    """Generate detailed soil chemistry, pH correction, organic matter, and fertility improvement guidance."""
    query_lower = query.lower()
    is_alkaline = ctx.soil_type_or_ph == "alkaline_soil" or "alkaline" in query_lower or "saline" in query_lower or "क्षारीय" in query or "खारवट" in query or "चोपण" in query
    is_acidic = ctx.soil_type_or_ph == "acidic_soil" or "acidic" in query_lower or "acid" in query_lower or "अम्लीय" in query or "आंबट" in query
    is_testing = ctx.soil_type_or_ph == "soil_testing" or "test" in query_lower or "जांच" in query or "परीक्षण" in query

    if is_alkaline:
        if lang == "hi":
            return (
                "### क्षारीय व लवणीय मिट्टी (Alkaline / Saline Soil, pH > 8.0) का सुधार:\n\n"
                "• **सीधा उत्तर**: उच्च pH (क्षारीयता) के कारण मिट्टी में सोडियम की मात्रा बढ़ जाती है और फॉस्फोरस तथा जिंक पौधों को नहीं मिल पाते। इसका सर्वोत्तम सुधार **जिप्सम (Gypsum)** और **हरी खाद** से होता है।\n\n"
                "• **सुधार के 4 कदम**:\n"
                "  1. **कृषि जिप्सम ($CaSO_4 \\cdot 2H_2O$)**: मिट्टी परीक्षण के अनुसार 2–5 टन प्रति हेक्टेयर जिप्सम खेत में जुताई कर मिलाएं।\n"
                "  2. **जल निक्षालन (Leaching)**: जिप्सम मिलाने के बाद खेत में 15–20 दिन पानी भरकर रखें ताकि अतिरिक्त लवण नीचे चले जाएं।\n"
                "  3. **हरी खाद (ढैंचा)**: ढैंचा क्षारीय मिट्टी में अच्छी तरह उगता है। 45 दिन बाद इसे मिट्टी में पलटें, इससे पैदा होने वाले कार्बनिक अम्ल pH को घटाते हैं।\n"
                "  4. **उर्वरक चयन**: यूरिया की जगह अमोनियम सल्फेट और एसएसपी (Single Super Phosphate) का प्रयोग करें।\n\n"
                "• **CropSense AI टूल**: मिट्टी प्रकार वर्गीकरण के लिए **Soil Classification** टूल देखें।"
            )
        elif lang == "kn":
            return (
                "### ಕ್ಷಾರ ಮಣ್ಣಿನ ಸುಧಾರಣೆ (Alkaline Soil Management - pH > 8.0):\n\n"
                "• **ನೇರ ಉತ್ತರ**: ಕ್ಷಾರ ಮಣ್ಣಿನಲ್ಲಿ ಜಿಪ್ಸಮ್ ಬಳಕೆ ಮತ್ತು ಹಸಿರೆಲೆ ಗೊಬ್ಬರ ಅತ್ಯುತ್ತಮ ಪರಿಹಾರವಾಗಿದೆ.\n\n"
                "• **ಕ್ರಮಗಳು**:\n"
                "  - ಮಣ್ಣು ಪರೀಕ್ಷೆ ಆಧಾರದ ಮೇಲೆ ಜಿಪ್ಸಮ್ ಸೇರಿಸಿ ನೀರು ನಿಲ್ಲಿಸಿ ಲವಣಗಳನ್ನು ಇಂಗಿಸಿ.\n"
                "  - ಡೈಂಚಾ ಹಸಿರೆಲೆ ಗೊಬ್ಬರವನ್ನು ಮಣ್ಣಿನಲ್ಲಿ ಕರಗಿಸಿ.\n"
                "  - ಆಮ್ಲೀಯ ಸ್ವಭಾವದ ರಸಗೊಬ್ಬರಗಳನ್ನು (ಅಮೋನಿಯಂ ಸಲ್ಫೇಟ್) ಬಳಸಿ.\n\n"
                "• **CropSense ಸಲಹೆ**: ಮಣ್ಣಿನ ಮಾಹಿತಿಗಾಗಿ **Soil Classification** ಸಾಧನ ಬಳಸಿ."
            )
        elif lang == "mr":
            return (
                "### क्षारपड व चोपण जमीन (Alkaline Soil, pH > 8.0) सुधारणा:\n\n"
                "• **थेट उत्तर**: जमिनीचा सामू (pH) जास्त असल्यास स्फुरद आणि जस्त पिकांना मिळत नाही. जमिनीची सुपीकता सुधारण्यासाठी **जिप्सम** आणि **धैंचाची हिरवळीची खते** सर्वोत्तम उपाय आहेत.\n\n"
                "• **सुधारणा पद्धती**:\n"
                "  1. माती परीक्षणानुसार जिप्सम टाकून शेतात पाणी साठवून क्षार वाहून काढावेत (Leaching).\n"
                "  2. धैंचा पेरून ४५ दिवसांनी जमिनीत गाडावा.\n"
                "  3. अमोनियम सल्फेट व सिंगल सुपर फॉस्फेट खतांचा वापर करावा.\n\n"
                "• **CropSense AI साधन**: जमिनीच्या अधिक माहितीसाठी **Soil Classification** टूल वापरा."
            )
        else:
            return (
                "### Reclamation of Alkaline & Sodic Soils (pH > 8.0):\n\n"
                "• **Direct Answer**: High exchangeable sodium percentage (ESP) disperses clay particles and binds micronutrients. Primary chemical remediation requires **Agricultural Gypsum ($CaSO_4 \\cdot 2H_2O$)** combined with organic matter.\n\n"
                "• **Reclamation Protocol**:\n"
                "  1. **Gypsum Requirement (GR)**: Broadcast 2–5 tonnes/ha agricultural gypsum based on soil ESP, incorporating it into the top 10–15 cm.\n"
                "  2. **Ponding & Leaching**: Flood fields with good quality irrigation water for 15–20 days to exchange sodium with calcium and leach soluble salts past root zones.\n"
                "  3. **Green Manuring with Dhaincha (*Sesbania aculeata*)**: High tolerance to sodicity; releases carbonic and organic acids during decomposition to lower soil pH.\n"
                "  4. **Acidifying Fertilizers**: Substitute Urea with Ammonium Sulphate; use Single Super Phosphate (SSP) containing 11% Sulfur.\n\n"
                "• **CropSense Tool**: For computer-vision soil categorization, access the **Soil Classification** module."
            )

    if is_acidic:
        if lang == "hi":
            return (
                "### अम्लीय मिट्टी (Acidic Soil, pH < 6.0) का सुधार:\n\n"
                "• **सीधा उत्तर**: कम pH (अम्लीयता) होने पर मिट्टी में एल्युमिनियम और मैंगनीज की विषाक्तता बढ़ जाती है तथा फॉस्फोरस लॉक हो जाता है। इसका सुधार **कृषि चूना (Agricultural Lime / $CaCO_3$)** से किया जाता है।\n\n"
                "• **सुधार के उपाय**:\n"
                "  1. **चूना प्रयोग**: बुवाई से 20–30 दिन पहले प्रति हेक्टेयर 1.5 से 3 टन बुझा हुआ चूना या डोलोमाइट मिट्टी में अच्छी तरह मिलाएं।\n"
                "  2. **रॉक फॉस्फेट**: अम्लीय मिट्टी में डीएपी की जगह रॉक फॉस्फेट का प्रयोग करें, जो धीरे-धीरे घुलकर पोषण देता है।\n"
                "  3. **गोबर की खाद**: 8–10 टन सड़ी गोबर खाद डालने से मिट्टी की बफरिंग क्षमता सुधरती है।\n\n"
                "• **सावधानी**: चूना और अमोनियम युक्त खाद को कभी एक साथ न मिलाएं, अन्यथा अमोनिया गैस बनकर उड़ जाएगी।"
            )
        elif lang == "kn":
            return (
                "### ಆಮ್ಲ ಮಣ್ಣಿನ ಸುಧಾರಣೆ (Acidic Soil Management - pH < 6.0):\n\n"
                "• **ನೇರ ಉತ್ತರ**: ಆಮ್ಲ ಮಣ್ಣನ್ನು ಸುಧಾರಿಸಲು ಕೃಷಿ ಸುಣ್ಣ (Agricultural Lime) ಅಥವಾ ಡಾಲಮೈಟ್ ಬಳಸುವುದು ಅಗತ್ಯ.\n\n"
                "• **ಕ್ರಮಗಳು**:\n"
                "  - ಬಿತ್ತನೆಗೆ 20 ದಿನ ಮುನ್ನ ಹೆಕ್ಟೇರ್‌ಗೆ 1.5 ರಿಂದ 3 ಟನ್ ಸುಣ್ಣವನ್ನು ಮಣ್ಣಿಗೆ ಬೆರೆಸಿ.\n"
                "  - ರಾಕ್ ಫಾಸ್ಫೇಟ್ ರಂಜಕದ ಉತ್ತಮ ಮೂಲವಾಗಿದೆ.\n"
                "  - ಸಾವಯವ ಗೊಬ್ಬರವನ್ನು ಧಾರಾಳವಾಗಿ ಬಳಸಿ."
            )
        elif lang == "mr":
            return (
                "### आम्लधर्मीय जमीन (Acidic Soil, pH < 6.0) सुधारणा:\n\n"
                "• **थेट उत्तर**: जमिनीचा सामू कमी असल्यास **कळीचा चुना (Lime) किंवा डोलोमाईट** वापरून सामू पूर्ववत केला जातो.\n\n"
                "• **उपाययोजना**:\n"
                "  - पेरणीपूर्वी हेक्टरी १.५ ते ३ टन चुना जमिनीत चांगला मिसळावा.\n"
                "  - रासायनिक स्फुरदाऐवजी रॉक फॉस्फेटचा वापर करावा.\n"
                "  - शेणखत आणि सेंद्रिय खतांचा नियमित वापर वाढवावा."
            )
        else:
            return (
                "### Remediation of Acidic Agricultural Soils (pH < 6.0):\n\n"
                "• **Direct Answer**: Low pH induces aluminum and manganese toxicity while precipitating phosphorus into insoluble forms. Primary remediation relies on **Agricultural Liming ($CaCO_3$ or Dolomite)**.\n\n"
                "• **Remediation Protocol**:\n"
                "  1. **Lime Application**: Apply 1.5–3.0 tonnes/ha fine agricultural limestone 3–4 weeks prior to sowing, thoroughly discing into the ploughed layer.\n"
                "  2. **Dolomitic Limestone**: Preferred if soil tests reveal concurrent magnesium deficiency.\n"
                "  3. **Phosphorus Source**: Utilize powdered Rock Phosphate, which mobilizes efficiently in acidic regimes.\n"
                "  4. **Organic Matter Buffering**: Apply 10 tonnes/ha FYM to increase cation exchange capacity (CEC).\n\n"
                "• **Precaution**: Never mix agricultural lime concurrently with ammoniacal fertilizers, which causes severe gaseous ammonia volatilization."
            )

    # General 5-pillar soil fertility response
    if lang == "hi":
        return (
            "### मिट्टी की उर्वरता और स्वास्थ्य सुधारने के 5 वैज्ञानिक तरीके:\n\n"
            "1. **नियमित मिट्टी परीक्षण (Soil Testing)**:\n"
            "   - हर 2–3 साल में मिट्टी की जांच करवाएं। इससे मिट्टी का pH, जैविक कार्बन और N-P-K का स्तर पता चलता है।\n\n"
            "2. **जैविक पदार्थ बढ़ाएं (Organic Matter)**:\n"
            "   - प्रति हेक्टेयर 8–10 टन अच्छी सड़ी गोबर की खाद (FYM) या 2–3 टन वर्मीकम्पोस्ट बुवाई से पहले मिलाएं।\n\n"
            "3. **हरी खाद का प्रयोग (Green Manuring)**:\n"
            "   - वर्षा ऋतु से पहले ढैंचा या सनई बोएं और 45–50 दिन बाद मिट्टी में पलट दें। इससे मिट्टी में 20–25 किग्रा प्राकृतिक नाइट्रोजन जुड़ती है।\n\n"
            "4. **फसल चक्र अपनाएं (Crop Rotation)**:\n"
            "   - दलहनी फसलों (मूंग, उड़द, चना) को अनाज वाली फसलों के बाद लगाएं।\n\n"
            "5. **जैव उर्वरक (Biofertilizers)**:\n"
            "   - राइजोबियम, एजोटोबैक्टर और पीएसबी (PSB) का प्रयोग करें, जो मिट्टी में जमे फॉस्फोरस को घोलकर पौधों तक पहुंचाते हैं।\n\n"
            "• **CropSense AI टूल**: मिट्टी फोटो आधारित वर्ग जांच के लिए **Soil Classification** टूल देखें।"
        )
    elif lang == "kn":
        return (
            "### ಮಣ್ಣಿನ ಫಲವತ್ತತೆ ಮತ್ತು ಆರೋಗ್ಯವನ್ನು ಸುಧಾರಿಸುವ ವಿಧಾನಗಳು:\n\n"
            "1. **ಮಣ್ಣು ಪರೀಕ್ಷೆ**: ಪ್ರತಿ 2-3 ವರ್ಷಗಳಿಗೊಮ್ಮೆ ಮಣ್ಣು ಪರೀಕ್ಷೆ ನಡೆಸಿ.\n"
            "2. **ಸಾವಯವ ಗೊಬ್ಬರ ಬಳಕೆ**: ಹೆಕ್ಟೇರ್‌ಗೆ 8-10 ಟನ್ ಕೊಟ್ಟಿಗೆ ಗೊಬ್ಬರ ಅಥವಾ 2-3 ಟನ್ ಎರೆಹುಳು ಗೊಬ್ಬರ ಸೇರಿಸಿ.\n"
            "3. **ಹಸಿರೆಲೆ ಗೊಬ್ಬರ**: ಸೆಣಬು ಅಥವಾ ಡೈಂಚಾ ಬೆಳೆದು 45 ದಿನಗಳಲ್ಲಿ ಮಣ್ಣಿನಲ್ಲಿ ಕರಗಿಸಿ.\n"
            "4. **ಬೆಳೆ ಪರಿವರ್ತನೆ**: ಧಾನ್ಯ ಬೆಳೆಗಳ ನಂತರ ದ್ವಿದಳ ಧಾನ್ಯಗಳನ್ನು ಬೆಳೆಯಿರಿ.\n"
            "5. **ಜೈವಿಕ ಗೊಬ್ಬರಗಳು**: ರೈಜೋಬಿಯಂ ಮತ್ತು ಪಿಎಸ್‌ಬಿ ಜೈವಿಕ ಗೊಬ್ಬರಗಳನ್ನು ಬಳಸಿ."
        )
    elif lang == "mr":
        return (
            "### जमिनीची सुपीकता सुधारण्यासाठी ५ महत्त्वाचे उपाय:\n\n"
            "1. **नियमित माती परीक्षण**: दर २-३ वर्षांनी माती परीक्षण करून सामू (pH) आणि अन्नद्रव्ये तपासा.\n"
            "2. **सेंद्रिय खतांचा वापर**: हेक्टरी ८ ते १० टन चांगले कुजलेले शेणखत किंवा २-३ टन गांडूळ खत मिसळा.\n"
            "3. **हिरवळीची खते**: ताग किंवा धैंचा पेरून ४५ दिवसांनी जमिनीत गाडा.\n"
            "4. **पिकांची फेरपालट**: तृणधान्यानंतर कडधान्य पिकांची लागवड करा.\n"
            "5. **जिवाणू खते (Biofertilizers)**: रायझोबियम, ॲझोटोबॅक्टर आणि पीएसबीचा वापर करा."
        )
    else:
        return (
            "### 5 Evidence-Based Practices to Improve Soil Fertility:\n\n"
            "1. **Conduct Regular Soil Testing**:\n"
            "   - Test soil pH, Electrical Conductivity (EC), Organic Carbon (OC), and available NPK every 2–3 years to avoid over- or under-fertilization.\n\n"
            "2. **Incorporate Organic Matter**:\n"
            "   - Apply 8–10 tonnes/ha well-decomposed Farmyard Manure (FYM) or 2–3 tonnes/ha vermicompost prior to primary tillage to build soil structure and microbial diversity.\n\n"
            "3. **Green Manuring**:\n"
            "   - Sow fast-growing leguminous green manure crops like Dhaincha (*Sesbania aculeata*) or Sunhemp (*Crotalaria juncea*) and incorporate them at 45–50 days to add 20–25 kg N/ha naturally.\n\n"
            "4. **Legume-Based Crop Rotation**:\n"
            "   - Rotate heavy-feeding cereals (rice, wheat, maize) with pulses (chickpea, green gram, pigeon pea) to naturally fix atmospheric nitrogen and disrupt pest cycles.\n\n"
            "5. **Inoculate with Biofertilizers**:\n"
            "   - Treat seeds or soil with Rhizobium (for pulses), Azotobacter/Azospirillum (for cereals), and Phosphate Solubilizing Bacteria (PSB) to mobilize fixed phosphorus.\n\n"
            "• **CropSense Tool**: Check soil class predictions via the **Soil Classification** module."
        )


def generate_fertilizer_knowledge_response(ctx: AgriculturalContext, query: str, lang: str) -> str:
    """Generate detailed fertilizer selection, NPK vs Urea comparison, and nutrient deficiency advice."""
    query_lower = query.lower()
    is_npk_urea = ("19:19:19" in query_lower or "npk" in query_lower) and ("urea" in query_lower or "यूरिया" in query or "difference" in query_lower or "अंतर" in query or "फरक" in query or "ವ್ಯತ್ಯಾಸ" in query)
    is_nitrogen = ctx.nutrient_or_fertilizer in ("urea", "nitrogen") or "nitrogen" in query_lower or "नाइट्रोजन" in query or "नत्र" in query or "ಸಾರಜನಕ" in query
    is_zinc = ctx.nutrient_or_fertilizer == "zinc" or "zinc" in query_lower or "जिंक" in query or "जस्त" in query or "ಸತು" in query
    is_dap = ctx.nutrient_or_fertilizer == "dap" or "dap" in query_lower or "डीएपी" in query

    if is_npk_urea:
        if lang == "hi":
            return (
                "### NPK 19:19:19 और यूरिया (Urea) में मुख्य अंतर:\n\n"
                "• **पोषक तत्व संरचना**:\n"
                "  - **यूरिया (Urea)**: इसमें केवल **46% नाइट्रोजन (N)** होता है। यह सिर्फ वानस्पतिक वृद्धि (पत्तियां और तना) बढ़ाता है।\n"
                "  - **NPK 19:19:19**: यह एक 100% जल-घुलनशील संतुलित उर्वरक है, जिसमें **19% नाइट्रोजन, 19% फॉस्फोरस ($P_2O_5$), और 19% पोटैशियम ($K_2O$)** समान अनुपात में होते हैं।\n\n"
                "• **प्रयोग का उद्देश्य और समय**:\n"
                "  - **यूरिया**: बुवाई के समय (बेसल) तथा कल्ले फूटते समय (टिलरिंग) मिट्टी में डाला जाता है।\n"
                "  - **NPK 19:19:19**: पौधे की प्रारंभिक अवस्था तथा फूल आने से पहले पर्णीय छिड़काव (Foliar Spray) या ड्रिप (Fertigation) के लिए उत्तम है। यह जड़, तने और फूल तीनों को एक साथ पोषण देता है।\n\n"
                "• **सुझाव**: किसी भी उर्वरक का प्रयोग हमेशा मिट्टी परीक्षण और फसल की वृद्धि अवस्था के अनुसार ही करें। सटीक मात्रा के लिए CropSense **Fertilizer Recommendation** टूल का प्रयोग करें।"
            )
        elif lang == "kn":
            return (
                "### NPK 19:19:19 ಮತ್ತು ಯೂರಿಯಾ ನಡುವಿನ ಪ್ರಮುಖ ವ್ಯತ್ಯಾಸಗಳು:\n\n"
                "• **ಪೋಷಕಾಂಶಗಳ ಸಂಯೋಜನೆ**:\n"
                "  - **ಯೂರಿಯಾ**: ಇದರಲ್ಲಿ ಕೇವಲ **46% ಸಾರಜನಕ (N)** ಇರುತ್ತದೆ. ಇದು ಕೇವಲ ಸಸ್ಯದ ಎಲೆ ಮತ್ತು ಕಾಂಡದ ಬೆಳವಣಿಗೆಗೆ ಸಹಕಾರಿ.\n"
                "  - **NPK 19:19:19**: ಇದು ಸಮತೋಲಿತ ಗೊಬ್ಬರವಾಗಿದ್ದು, ಸಮಾನ ಪ್ರಮಾಣದಲ್ಲಿ **19% ಸಾರಜನಕ, 19% ರಂಜಕ ಮತ್ತು 19% ಪೊಟ್ಯಾಸಿಯಮ್** ಹೊಂದಿರುತ್ತದೆ.\n\n"
                "• **ಬಳಕೆಯ ವಿಧಾನ**:\n"
                "  - **ಯೂರಿಯಾ**: ಬಿತ್ತನೆ ಸಮಯದಲ್ಲಿ ಮತ್ತು ಸಸಿ ಬೆಳೆಯುವ ಹಂತದಲ್ಲಿ ಮಣ್ಣಿಗೆ ನೀಡಲಾಗುತ್ತದೆ.\n"
                "  - **NPK 19:19:19**: ಎಲೆಗಳ ಮೇಲೆ ಸಿಂಪಡಿಸಲು (Foliar Spray) ಅಥವಾ ಹನಿ ನೀರಾವರಿ ಮೂಲಕ ನೀಡಲು ಅತ್ಯುತ್ತಮ.\n\n"
                "• **ಸಲಹೆ**: ನಿಖರ ಪ್ರಮಾಣಕ್ಕಾಗಿ CropSense **Fertilizer Recommendation** ಸಾಧನ ಬಳಸಿ."
            )
        elif lang == "mr":
            return (
                "### NPK 19:19:19 आणि युरिया (Urea) मधील मुख्य फरक:\n\n"
                "• **घटकांचे प्रमाण**:\n"
                "  - **युरिया**: यामध्ये केवळ **46% नायट्रोजन (N)** असतो, जो झाडांच्या शाकीय वाढीसाठी उपयुक्त आहे.\n"
                "  - **NPK 19:19:19**: हे 100% पाण्यात विरघळणारे खत असून यात **19% नायट्रोजन, 19% फॉस्फरस आणि 19% पोटॅश** समान प्रमाणात असतात.\n\n"
                "• **वापरण्याचा उद्देश आणि वेळ**:\n"
                "  - **युरिया**: पेरणीच्या वेळी व फुटवे फुटण्याच्या काळात जमिनीतून दिला जातो.\n"
                "  - **NPK 19:19:19**: झाडाच्या वाढीच्या सुरुवातीच्या टप्प्यात आणि फुले येण्यापूर्वी फवारणी किंवा ठिबकद्वारे देण्यासाठी सर्वोत्तम आहे.\n\n"
                "• **CropSense AI साधन**: आपल्या पिकासाठी योग्य खत निवडण्यासाठी **Fertilizer Recommendation** टूल वापरा."
            )
        else:
            return (
                "### Key Differences Between NPK 19:19:19 and Urea:\n\n"
                "• **Nutrient Composition**:\n"
                "  - **Urea**: Contains **46% Nitrogen (N)** only. It drives leafy and vegetative growth.\n"
                "  - **NPK 19:19:19**: A 100% water-soluble balanced complex providing **19% Nitrogen, 19% Phosphorus ($P_2O_5$), and 19% Potassium ($K_2O$)** in equal proportion.\n\n"
                "• **Application Purpose & Method**:\n"
                "  - **Urea**: Applied directly to the soil as a basal or top-dressing during vegetative and tillering stages.\n"
                "  - **NPK 19:19:19**: Ideal for foliar spraying (5–10 g/L water) or drip fertigation to support root development, stem strength, and early flowering simultaneously.\n\n"
                "• **Guidance**: Always calibrate exact fertilizer quantities according to your soil test report, crop growth stage, and use the CropSense **Fertilizer Recommendation** tool."
            )

    if is_nitrogen:
        crop_en = ctx.crop if ctx.crop else "crop"
        crop_hi = "धान (Rice)" if ctx.crop == "rice" else "आपकी फसल"
        if lang == "hi":
            return (
                f"### {crop_hi} में नाइट्रोजन की कमी और खाद प्रबंधन:\n\n"
                "• **नाइट्रोजन की कमी के लक्षण**: पौधे की निचली व पुरानी पत्तियां एकसमान रूप से पीली पड़ने लगती हैं, पौधे का विकास रुक जाता है और कल्ले कम निकलते हैं।\n\n"
                "• **उर्वरक सुझाव**:\n"
                "  - **यूरिया (Urea, 46% N)**: नाइट्रोजन का सबसे प्रभावी स्रोत है। धान के लिए सामान्यतः 100–120 किग्रा नाइट्रोजन प्रति हेक्टेयर की आवश्यकता होती है (लगभग 200–250 किग्रा यूरिया)।\n"
                "  - **अमोनियम सल्फेट (21% N + 24% S)**: यदि मिट्टी क्षारीय है या सल्फर की भी कमी है, तो यह उत्तम विकल्प है।\n\n"
                "• **विभाजित मात्रा (Split Application)**:\n"
                "  - 1/3 भाग रोपाई/बुवाई के समय (बेसल डोज)।\n"
                "  - 1/3 भाग कल्ले निकलते समय (टिलरिंग स्टेज - रोपाई के 20–25 दिन बाद)।\n"
                "  - 1/3 भाग बाली निकलने से पहले (पैनिकल इनीशिएशन स्टेज)।\n\n"
                "• **सावधानी**: अधिक यूरिया डालने से फसल गिर सकती है (लॉजिंग) और कीट-रोग का प्रकोप बढ़ सकता है। सटीक मात्रा के लिए मिट्टी परीक्षण रिपोर्ट व CropSense **Fertilizer Recommendation** टूल का प्रयोग करें।"
            )
        elif lang == "kn":
            return (
                f"### {crop_en.capitalize()} ಬೆಳೆಯಲ್ಲಿ ಸಾರಜನಕ ಕೊರತೆ ಮತ್ತು ರಸಗೊಬ್ಬರ ನಿರ್ವಹಣೆ:\n\n"
                "• **ಸಾರಜನಕ ಕೊರತೆಯ ಲಕ್ಷಣಗಳು**: ಕೆಳಗಿನ ಹಳೆಯ ಎಲೆಗಳು ಹಳದಿಯಾಗುವುದು, ಬೆಳವಣಿಗೆ ಕುಂಠಿತವಾಗುವುದು ಮತ್ತು ಕಡಿಮೆ ಕವಲುಗಳು ಬರುವುದು.\n\n"
                "• **ಶಿಫಾರಸು ಮಾಡಿದ ರಸಗೊಬ್ಬರಗಳು**:\n"
                "  - **ಯೂರಿಯಾ (Urea - 46% N)**: ಅತ್ಯುತ್ತಮ ಸಾರಜನಕ ಮೂಲ. ಭತ್ತಕ್ಕೆ ಸಾಮಾನ್ಯವಾಗಿ ಹೆಕ್ಟೇರ್‌ಗೆ 100-120 ಕೆಜಿ ಸಾರಜನಕ ಅಗತ್ಯವಿದೆ.\n"
                "  - **ಅಮೋನಿಯಂ ಸಲ್ಫೇಟ್ (21% N + 24% S)**: ಗಂಧಕದ ಕೊರತೆ ಇರುವ ಮಣ್ಣಿಗೆ ಉತ್ತಮ.\n\n"
                "• **ಹಂತವಾರು ಬಳಕೆ (Split Application)**:\n"
                "  - 1/3 ಭಾಗ ನಾಟಿ ಮಾಡುವಾಗ (ಆರಂಭಿಕ).\n"
                "  - 1/3 ಭಾಗ ಕವಲೊಡೆಯುವ ಹಂತದಲ್ಲಿ (20–25 ದಿನಗಳ ನಂತರ).\n"
                "  - 1/3 ಭಾಗ ತೆನೆ ಕಟ್ಟುವ ಮುನ್ನ.\n\n"
                "• **ಎಚ್ಚರಿಕೆ**: ಅತಿಯಾದ ಯೂರಿಯಾ ಬಳಕೆಯಿಂದ ಬೆಳೆ ನೆಲಕಚ್ಚುವ ಸಾಧ್ಯತೆ ಇರುತ್ತದೆ. ಮಣ್ಣು ಪರೀಕ್ಷೆ ವರದಿ ಆಧರಿಸಿ ಬಳಸಿ."
            )
        elif lang == "mr":
            return (
                f"### {crop_en.capitalize()} पिकातील नायट्रोजनची कमतरता आणि खत व्यवस्थापन:\n\n"
                "• **नायट्रोजन कमतरतेची लक्षणे**: पिकाची खालची जुनी पाने एकसारखी पिवळी पडतात, वाढ खुंटते आणि फुटवे कमी येतात.\n\n"
                "• **खतांचे पर्याय**:\n"
                "  - **युरिया (Urea 46% N)**: नायट्रोजनचा सर्वात स्वस्त व प्रभावी स्रोत.\n"
                "  - **अमोनियम सल्फेट (21% N + 24% S)**: जर जमिनीत गंधकाचीही कमतरता असेल तर हे अधिक फायदेशीर ठरते.\n\n"
                "• **खत देण्याची पद्धत (हप्त्यांमध्ये)**:\n"
                "  - 1/3 मात्रा पेरणी/लावणीच्या वेळी (बेसल डोस).\n"
                "  - 1/3 मात्रा फुटवे फुटताना (लावणीनंतर 20-25 दिवसांनी).\n"
                "  - 1/3 मात्रा पोटरीच्या अवस्थेत (फुलोऱ्यापूर्वी).\n\n"
                "• **टीप**: अधिक युरिया दिल्यास पीक लोळण्याची शक्यता वाढते. अचूक प्रमाणासाठी CropSense **Fertilizer Recommendation** साधन वापरा."
            )
        else:
            return (
                f"### Nitrogen Deficiency & Fertilizer Guidance for {crop_en.capitalize()}:\n\n"
                "• **Deficiency Symptoms**: Uniform yellowing (chlorosis) of older lower leaves, stunted vegetative growth, and reduced tillering.\n\n"
                "• **Recommended Fertilizer Sources**:\n"
                "  - **Urea (46% N)**: Primary, high-efficiency nitrogen source. For rice/wheat, standard requirement is typically 100–120 kg N/ha (approx. 200–250 kg Urea/ha).\n"
                "  - **Ammonium Sulphate (21% N + 24% S)**: Excellent if your soil also tests low for sulfur or has slightly alkaline pH.\n\n"
                "• **Split Application Schedule**:\n"
                "  - 1/3 dose as basal during sowing/transplanting.\n"
                "  - 1/3 dose at active tillering (20–25 days after transplanting).\n"
                "  - 1/3 dose just before panicle initiation/flowering.\n\n"
                "• **Important Note**: Excessive nitrogen leads to vegetative lodging and makes crops vulnerable to pest attacks. Always adjust exact rates based on your soil test values and use the CropSense **Fertilizer Recommendation** tool."
            )

    if is_zinc:
        if lang == "hi":
            return (
                "### जिंक (Zinc) की कमी के लक्षण और खाद प्रबंधन:\n\n"
                "• **सीधा उत्तर**: धान में जिंक की कमी से प्रसिद्ध **खैरा रोग (Khaira Disease)** होता है, जिसमें पत्तियों पर कत्थई/भूरे रंग के धब्बे पड़ जाते हैं और पौधा बौना रह जाता है। मक्का में इसे 'सफेद कली' (White Bud) कहते हैं।\n\n"
                "• **उपचार**:\n"
                "  1. **बुवाई के समय**: 25 किग्रा जिंक सल्फेट (21% Zn) प्रति हेक्टेयर खेत की अंतिम जुताई में डालें।\n"
                "  2. **खड़ी फसल में छिड़काव**: 5 ग्राम जिंक सल्फेट + 2.5 ग्राम बुझा हुआ चूना प्रति लीटर पानी में घोलकर छिड़कें।\n\n"
                "• **महत्वपूर्ण सावधानी**: जिंक सल्फेट और डीएपी (DAP) को कभी एक साथ मिलाकर न डालें, इससे जिंक फॉस्फेट बन जाता है जो पौधे नहीं ले पाते।"
            )
        elif lang == "kn":
            return (
                "### ಸತುವಿನ ಕೊರತೆ (Zinc Deficiency) ಮತ್ತು ನಿರ್ವಹಣೆ:\n\n"
                "• **ನೇರ ಉತ್ತರ**: ಭತ್ತದಲ್ಲಿ ಸತುವಿನ ಕೊರತೆಯಿಂದ ಎಲೆಗಳ ಮೇಲೆ ಕಂದು ಬಣ್ಣದ ಚುಕ್ಕೆಗಳು ಕಾಣಿಸಿಕೊಳ್ಳುತ್ತವೆ (ಖೈರಾ ರೋಗ).\n\n"
                "• **ಪರಿಹಾರ**:\n"
                "  - ಹೆಕ್ಟೇರ್‌ಗೆ 25 ಕೆಜಿ ಜಿಂಕ್ ಸಲ್ಫೇಟ್ ಅನ್ನು ಕೊನೆಯ ಉಳುಮೆಯ ಸಮಯದಲ್ಲಿ ಮಣ್ಣಿಗೆ ಸೇರಿಸಿ.\n"
                "  - ಅಥವಾ 5 ಗ್ರಾಂ ಜಿಂಕ್ ಸಲ್ಫೇಟ್ ಸಿಂಪಡಿಸಿ.\n\n"
                "• **ಎಚ್ಚರಿಕೆ**: ಜಿಂಕ್ ಸಲ್ಫೇಟ್ ಮತ್ತು ಡಿಎಪಿ ಗೊಬ್ಬರವನ್ನು ಒಟ್ಟಿಗೆ ಬೆರೆಸಬೇಡಿ."
            )
        elif lang == "mr":
            return (
                "### जस्त (Zinc) ची कमतरता व खत व्यवस्थापन:\n\n"
                "• **थेट उत्तर**: भातामध्ये जस्ताच्या कमतरतेमुळे खैरा रोग होतो आणि पानांवर तांबूस डाग पडतात. मक्यामध्ये पानांचा शेंडा पांढरा पडतो.\n\n"
                "• **उपाययोजना**:\n"
                "  - पेरणीच्या वेळी हेक्टरी २५ किलो झिंक सल्फेट जमिनीत द्यावे.\n"
                "  - उभ्या पिकात ५ ग्रॅम झिंक सल्फेट अधिक २.५ ग्रॅम चुना प्रति लिटर पाण्यात मिसळून फवारणी करावी.\n\n"
                "• **सावधगिरी**: झिंक सल्फेट आणि डीएपी कधीही एकत्र मिसळू नका."
            )
        else:
            return (
                "### Zinc Deficiency Diagnosis & Corrective Management:\n\n"
                "• **Direct Answer**: Induces Khaira disease in paddy (chlorotic rusty brown foliar pigmentation) and 'White Bud' in maize. Stunts internodal elongation and delays maturity.\n\n"
                "• **Corrective Action**:\n"
                "  1. **Basal Application**: Broadcast 25 kg/ha Zinc Sulphate Heptahydrate (21% Zn) or 15 kg/ha Monohydrate (33% Zn) during final land preparation.\n"
                "  2. **Foliar Remediation**: Dissolve 5.0 g Zinc Sulphate + 2.5 g Slaked Lime per litre of water; spray twice at 10-day intervals.\n\n"
                "• **Crucial Incompatibility Precaution**: Never tank-mix Zinc Sulphate with Phosphatic fertilizers (DAP/SSP); it forms insoluble Zinc Phosphate, rendering both nutrients unavailable."
            )

    # General Nitrogen / Fertilizer guidance
    crop_display = ctx.crop.capitalize() if ctx.crop else "crops"
    if lang == "hi":
        return (
            f"### {crop_display} के लिए संतुलित उर्वरक (Fertilizer) प्रबंधन:\n\n"
            "• **संतुलित पोषण का नियम**: केवल यूरिया डालने से फसल कमजोर होती है और कीटों का प्रकोप बढ़ता है। हमेशा N-P-K का संतुलित अनुपात (अनाज के लिए सामान्यतः 4:2:1) बनाए रखें।\n\n"
            "• **खाद देने का सही समय (विभाजित मात्रा)**:\n"
            "  1. **बुवाई के समय (Basal)**: फॉस्फोरस (DAP/SSP) और पोटाश (MOP) की पूरी मात्रा तथा नाइट्रोजन की 1/3 मात्रा डालें।\n"
            "  2. **कल्ले फूटते समय (Tillering)**: यूरिया की दूसरी खुराक (1/3 भाग) दें।\n"
            "  3. **फूल/बाली निकलने से पहले**: यूरिया की अंतिम खुराक दें।\n\n"
            "• **CropSense AI टूल**: मिट्टी परीक्षण के N, P, K और pH मान के अनुसार सटीक उर्वरक जानने के लिए **Fertilizer Recommendation** टूल का प्रयोग करें।"
        )
    elif lang == "kn":
        return (
            f"### {crop_display} ಬೆಳೆಗೆ ಸಮತೋಲಿತ ರಸಗೊಬ್ಬರ ನಿರ್ವಹಣೆ:\n\n"
            "• **ಸಲಹೆ**: ಕೇವಲ ಯೂರಿಯಾ ಬಳಸಬೇಡಿ. ಸಾರಜನಕ, ರಂಜಕ ಮತ್ತು ಪೊಟ್ಯಾಶ್ (NPK) ಸಮತೋಲಿತ ಪ್ರಮಾಣದಲ್ಲಿ ನೀಡಿ.\n"
            "• **ಹಂತವಾರು ಬಳಕೆ**:\n"
            "  - ಬಿತ್ತನೆಗೆ ಮುನ್ನ: ರಂಜಕ ಮತ್ತು ಪೊಟ್ಯಾಶ್ ಪೂರ್ಣ ಪ್ರಮಾಣ, ಸಾರಜನಕದ ಮೂರನೇ ಒಂದು ಭಾಗ.\n"
            "  - ಕವಲೊಡೆಯುವಾಗ: ಸಾರಜನಕದ ಎರಡನೇ ಕಂತು.\n"
            "• **CropSense ಸಲಹೆ**: ನಿಖರ ಪ್ರಮಾಣಕ್ಕಾಗಿ **Fertilizer Recommendation** ಸಾಧನ ಬಳಸಿ."
        )
    elif lang == "mr":
        return (
            f"### {crop_display} पिकासाठी संतुलित खत व्यवस्थापन:\n\n"
            "• **मार्गदर्शन**: केवळ युरिया वापरल्याने पिकांची रोगप्रतिकारक शक्ती कमी होते. नत्र, स्फुरद आणि पालाश (NPK) योग्य प्रमाणात द्या.\n"
            "• **खतांचे हप्ते**:\n"
            "  - पेरणीच्या वेळी: पूर्ण स्फुरद व पालाश आणि १/३ नत्र (बेसल डोस).\n"
            "  - फुटवे फुटताना: १/३ नत्र.\n"
            "• **CropSense AI साधन**: अचूक खताच्या प्रमाणासाठी **Fertilizer Recommendation** टूल वापरा."
        )
    else:
        return (
            f"### Balanced Crop Nutrition & Fertilizer Strategy for {crop_display}:\n\n"
            "• **Agronomic Foundation**: Monolithic reliance on Urea causes vegetative lodging and succulence to pests. Follow balanced N:P:K stoichiometry (typically 4:2:1 for cereals, 1:2:1 for legumes).\n\n"
            "• **Split Application Schedule**:\n"
            "  1. **Basal Dressing**: 100% of Phosphorus (DAP/SSP), 100% of Potassium (MOP), and 1/3 of total Nitrogen.\n"
            "  2. **Top Dressing 1 (Active Tillering)**: 1/3 of Nitrogen applied to moist soil.\n"
            "  3. **Top Dressing 2 (Panicle Initiation / Pre-bloom)**: Final 1/3 Nitrogen.\n\n"
            "• **CropSense ML Recommendation**: Feed your soil NPK test scores into the **Fertilizer Recommendation** tool for precise prescriptive dosage."
        )


def generate_yield_knowledge_response(ctx: AgriculturalContext, query: str, lang: str) -> str:
    """Generate realistic crop yield benchmarks and agronomic yield gap analysis."""
    crop_display = ctx.crop.capitalize() if ctx.crop else "major crops"
    is_wheat = ctx.crop == "wheat" or "wheat" in query.lower() or "गेहूं" in query or "गहू" in query or "ಗೋಧಿ" in query
    is_rice = ctx.crop == "rice" or "rice" in query.lower() or "धान" in query or "भात" in query or "ಭತ್ತ" in query
    is_cotton = ctx.crop == "cotton" or "cotton" in query.lower() or "कपास" in query or "कापूस" in query

    if lang == "hi":
        return (
            f"### {crop_display} की अनुमानित पैदावार और उपज बढ़ाने के 5 मुख्य कारक:\n\n"
            "• **औसत उपज बेंचमार्क (अच्छे प्रबंधन में)**:\n"
            "  - सिंचित **गेहूं**: **3.5 से 5.5 टन प्रति हेक्टेयर** (14 से 22 क्विंटल प्रति एकड़)।\n"
            "  - सिंचित **धान**: **3.5 से 6.5 टन प्रति हेक्टेयर** (14 से 26 क्विंटल प्रति एकड़)।\n"
            "  - **कपास**: **1.5 से 2.5 टन प्रति हेक्टेयर**।\n"
            "  - **मक्का**: **4.0 से 7.0 टन प्रति हेक्टेयर**।\n\n"
            "• **उपज बढ़ाने वाले 5 प्रमुख कारक**:\n"
            "  1. **प्रमाणित संकर/उन्नत बीज**: समय पर रोगरोधी किस्म का चयन।\n"
            "  2. **सटीक बुवाई समय**: समय पर बुवाई (गेहूं में देर होने पर प्रतिदिन 30–40 किग्रा/हेक्टेयर उपज घटती है)।\n"
            "  3. **संतुलित पोषण**: NPK के साथ जिंक और सल्फर का प्रयोग।\n"
            "  4. **महत्वपूर्ण अवस्थाओं पर सिंचाई**: ताज जड़ निकलने, कल्ले फूटने और दाना भरते समय पानी की कमी न होने दें।\n"
            "  5. **खरपतवार नियंत्रण**: बुवाई के 25–40 दिन के भीतर निराई-गुड़ाई अवश्य पूरी करें।\n\n"
            "• **CropSense AI टूल**: अपने विशिष्ट राज्य, जिले और मौसम के ऐतिहासिक डेटा पर आधारित मॉडल से उपज अनुमान के लिए **Yield Prediction** टूल पर जाएँ।"
        )
    elif lang == "kn":
        return (
            f"### {crop_display} ಬೆಳೆ ಇಳುವರಿ ಮತ್ತು ಉತ್ಪಾದಕತೆ ಹೆಚ್ಚಿಸುವ ಅಂಶಗಳು:\n\n"
            "• **ಸರಾಸರಿ ಇಳುವರಿ (ಹೆಕ್ಟೇರ್‌ಗೆ)**:\n"
            "  - ನೀರಾವರಿ ಗೋಧಿ: 3.5 ರಿಂದ 5.5 ಟನ್.\n"
            "  - ನೀರಾವರಿ ಭತ್ತ: 3.5 ರಿಂದ 6.5 ಟನ್.\n\n"
            "• **ಇಳುವರಿ ಹೆಚ್ಚಿಸುವ ಪ್ರಮುಖ ಅಂಶಗಳು**:\n"
            "  1. ಉತ್ತಮ ಗುಣಮಟ್ಟದ ಬೀಜಗಳ ಆಯ್ಕೆ.\n"
            "  2. ಸೂಕ್ತ ಸಮಯದಲ್ಲಿ ಬಿತ್ತನೆ.\n"
            "  3. ಸಮತೋಲಿತ ಪೋಷಕಾಂಶಗಳ ನಿರ್ವಹಣೆ.\n"
            "  4. ನಿರ್ಣಾಯಕ ಹಂತಗಳಲ್ಲಿ ಸಮಯೋಚಿತ ನೀರಾವರಿ.\n"
            "  5. ಕಳೆ ನಿರ್ವಹಣೆ.\n\n"
            "• **CropSense ಸಲಹೆ**: ನಿಖರ ಇಳುವರಿ ಅಂದಾಜಿಗಾಗಿ **Yield Prediction** ಸಾಧನ ಬಳಸಿ."
        )
    elif lang == "mr":
        return (
            f"### {crop_display} पिकाचे अपेक्षित उत्पादन व उत्पादन वाढीचे घटक:\n\n"
            "• **सरासरी उत्पादन अंदाज (हेक्टरी)**:\n"
            "  - बागायती गहू: ३.५ ते ५.५ टन (एकरला १४ ते २२ क्विंटल).\n"
            "  - बागायती भात: ३.५ ते ६.५ टन (एकरला १४ ते २६ क्विंटल).\n\n"
            "• **उत्पादन वाढवणारे ५ महत्त्वाचे घटक**:\n"
            "  1. प्रमाणित बियाणांची वेळेवर पेरणी.\n"
            "  2. संतुलित खत व्यवस्थापन (NPK + सूक्ष्म अन्नद्रव्ये).\n"
            "  3. संवेदनशील अवस्थेत पाणी व्यवस्थापन.\n"
            "  4. वेळेवर तण नियंत्रण.\n\n"
            "• **CropSense AI साधन**: आपल्या जिल्ह्यासाठी उत्पादन अंदाजासाठी **Yield Prediction** टूल वापरा."
        )
    else:
        return (
            f"### Expected Yield Benchmarks & Productivity Determinants for {crop_display}:\n\n"
            "• **Realistic Yield Benchmarks (Good Agronomic Practice)**:\n"
            "  - **Irrigated Wheat**: **3.5 to 5.5 tonnes/ha** (approx. 14–22 quintals/acre).\n"
            "  - **Irrigated Rice**: **3.5 to 6.5 tonnes/ha** (approx. 14–26 quintals/acre).\n"
            "  - **Cotton (Seed Cotton)**: **1.5 to 2.5 tonnes/ha**.\n"
            "  - **Maize (Grain)**: **4.0 to 7.0 tonnes/ha**.\n\n"
            "• **Top 5 Factors Governing Realized Field Yields**:\n"
            "  1. **Certified High-Yielding Genetic Stock**: Optimal germination index and disease resistance profile.\n"
            "  2. **Optimum Sowing Window**: Late planting compresses grain-filling duration, forfeiting 1–1.5% yield per day of delay.\n"
            "  3. **Balanced Stoichiometric Nutrition**: N-P-K combined with critical micronutrients (Zinc and Sulfur).\n"
            "  4. **Stress Mitigation at Critical Stages**: Maintaining soil moisture during root initiation, tillering, and anthesis.\n"
            "  5. **Early Weed Canopy Clearance**: Preventing competitive light and moisture robbery in the first 25–40 days.\n\n"
            "• **CropSense ML Yield Prediction**: For a fine-grained localized forecast based on state, district, crop, and historical trends, use the **Yield Prediction** module in the sidebar."
        )


def generate_general_agri_response(ctx: AgriculturalContext, query: str, lang: str) -> str:
    """Generate agronomic guidance for seeds, sowing, weeds, organic farming, and terminology."""
    is_seed = ctx.practice == "seed_treatment" or "seed" in query.lower() or "बीज" in query or "बियाणे" in query or "ಬೀಜ" in query
    is_weed = ctx.practice == "weed_management" or "weed" in query.lower() or "खरपतवार" in query or "तण" in query or "ಕಳೆ" in query
    is_organic = ctx.practice == "organic_farming" or "organic" in query.lower() or "जैविक" in query or "सेंद्रिय" in query or "ಸಾವಯವ" in query

    if is_seed:
        if lang == "hi":
            return (
                "### बीज उपचार (Seed Treatment) की वैज्ञानिक विधि:\n\n"
                "• **सीधा उत्तर**: बीज उपचार से अंकुरण प्रतिशत बढ़ता है और बीज तथा मिट्टी से फैलने वाले 80% रोग रुक जाते हैं।\n\n"
                "• **उपचार का क्रम (FIR नियम)**:\n"
                "  1. **F (Fungicide / फफूंदनाशक)**: पहले थीरम या कार्बेन्डाजिम (2 ग्राम प्रति किग्रा बीज) से उपचार करें।\n"
                "  2. **I (Insecticide / कीटनाशक)**: दीमक व रस चूसक कीटों से बचाव के लिए इमिडाक्लोप्रिड (3 मिली प्रति किग्रा) मिलाएं।\n"
                "  3. **R (Rhizobium / जैव उर्वरक)**: दलहनी फसलों में अंत में राइजोबियम या पीएसबी कल्चर (20 ग्राम प्रति किग्रा) से उपचार कर छाया में सुखाएं।\n\n"
                "• **सावधानी**: उपचारित बीज को कभी तेज धूप में न सुखाएं, इसे हमेशा छायादार स्थान पर ही सुखाकर बोएं।"
            )
        elif lang == "kn":
            return (
                "### ಬೀಜೋಪಚಾರ (Seed Treatment) ವಿಧಾನ ಮತ್ತು ಮಹತ್ವ:\n\n"
                "• **ನೇರ ಉತ್ತರ**: ಬೀಜೋಪಚಾರ ಮಾಡುವುದರಿಂದ ರೋಗ ಮತ್ತು ಕೀಟಗಳಿಂದ ಬೆಳೆಯನ್ನು ರಕ್ಷಿಸಬಹುದು.\n\n"
                "• **ಕ್ರಮ (FIR ನಿಯಮ)**:\n"
                "  1. ಶಿಲೀಂಧ್ರನಾಶಕ (ಥೀರಮ್ ಅಥವಾ ಕಾರ್ಬೆಂಡಾಜಿಮ್ 2 ಗ್ರಾಂ/ಕೆಜಿ).\n"
                "  2. ಕೀಟನಾಶಕ (ಇಮಿಡಾಕ್ಲೋಪ್ರಿಡ್).\n"
                "  3. ಜೈವಿಕ ಗೊಬ್ಬರ (ರೈಜೋಬಿಯಂ/ಪಿಎಸ್‌ಬಿ).\n\n"
                "• **ಎಚ್ಚರಿಕೆ**: ಸಂಸ್ಕರಿಸಿದ ಬೀಜಗಳನ್ನು ನೆರಳಿನಲ್ಲಿ ಒಣಗಿಸಿ ಬಿತ್ತನೆ ಮಾಡಿ."
            )
        elif lang == "mr":
            return (
                "### बीजप्रक्रिया (Seed Treatment) पद्धती:\n\n"
                "• **थेट उत्तर**: बीजप्रक्रियेमुळे बियाण्यांची उगवण क्षमता वाढते आणि सुरुवातीच्या कीड-रोगांपासून संरक्षण मिळते.\n\n"
                "• **FIR सूत्रानुसार क्रम**:\n"
                "  1. **F (बुरशीनाशक)**: थायरम किंवा कार्बेन्डाझिम (२ ग्रॅम/किलो).\n"
                "  2. **I (कीटकनाशक)**: इमिडाक्लोप्रिड (३ मिली/किलो).\n"
                "  3. **R (जिवाणू संವರ್ಧक)**: रायझोबियम किंवा पीएसबी (२० ग्रॅम/किलो).\n\n"
                "• **काळजी**: बियाणे सावलीत सुकवून लगेच पेरणी करावी."
            )
        else:
            return (
                "### Scientific Protocol for Seed Treatment (FIR Principle):\n\n"
                "• **Direct Answer**: Prophylactic seed treatment safeguards vulnerable seedlings against damping off, root rot, and early sucking pests, elevating germination vitality by 15–20%.\n\n"
                "• **Sequential Application Order (FIR Rule)**:\n"
                "  1. **Fungicide (F)**: Treat first with Thiram/Carbendazim (2 g/kg seed) or biological *Trichoderma viride* (5–10 g/kg).\n"
                "  2. **Insecticide (I)**: Coat with Imidacloprid 600 FS (3 ml/kg) or Thiamethoxam 30 FS to defend against termites and early sucking insects.\n"
                "  3. **Rhizobium / Biofertilizer (R)**: Inoculate finally with crop-specific Rhizobium/PSB slurry (20 g/kg).\n\n"
                "• **Crucial Precaution**: Always dry treated seeds in ambient shade; ultraviolet rays destroy living biofertilizer inoculants."
            )

    if is_weed:
        if lang == "hi":
            return (
                "### खरपतवार नियंत्रण (Weed Management) की प्रभावी विधियां:\n\n"
                "• **सीधा उत्तर**: फसल की प्रारंभिक अवस्था (बुवाई के पहले 20 से 45 दिन) 'क्रांतिक प्रतिस्पर्धा काल' (Critical Period) होता है। इस दौरान खेत को खरपतवार मुक्त रखना सबसे आवश्यक है।\n\n"
                "• **नियंत्रण के 3 तरीके**:\n"
                "  1. **यांत्रिक व निराई**: खुरपी से बुवाई के 20–25 दिन बाद पहली निराई और 40–45 दिन बाद दूसरी निराई करें।\n"
                "  2. **मल्चिंग (Mulching)**: फसल अवशेषों या काली प्लास्टिक मल्च से मिट्टी ढकने पर धूप न मिलने से खरपतवार नहीं उगते।\n"
                "  3. **फसल चक्र**: लगातार धान-गेहूं की जगह बीच में बरसीम या ढैंचा लगाएं, जिससे खरपतवारों का जीवन चक्र टूट जाता है।"
            )
        elif lang == "kn":
            return (
                "### ಕಳೆ ನಿರ್ವಹಣೆ (Weed Management) ವಿಧಾನಗಳು:\n\n"
                "• **ನೇರ ಉತ್ತರ**: ಬಿತ್ತನೆಯ ನಂತರದ ಮೊದಲ 20-45 ದಿನಗಳಲ್ಲಿ ಕಳೆಗಳನ್ನು ನಿಯಂತ್ರಿಸುವುದು ಅತಿ ಮುಖ್ಯವಾಗಿದೆ.\n\n"
                "• **ಕ್ರಮಗಳು**:\n"
                "  - ಕೈಯಿಂದ ಕಳೆ ಕೀಳುವುದು ಅಥವಾ ಎಡೆಕುಂಟೆ ಹೊಡೆಯುವುದು.\n"
                "  - ಮಲ್ಚಿಂಗ್ (ಹೊದಿಕೆ) ಮಾಡುವುದರಿಂದ ಕಳೆ ಬೆಳೆಯುವುದನ್ನು ತಡೆಯಬಹುದು.\n"
                "  - ಬೆಳೆ ಪರಿವರ್ತನೆ ಮಾಡುವುದು."
            )
        elif lang == "mr":
            return (
                "### तण नियंत्रण (Weed Management) उपाय:\n\n"
                "• **थेट उत्तर**: पिकांच्या वाढीच्या पहिल्या २० ते ४० दिवसांत तणमुक्त शेत ठेवणे सर्वाधिक महत्त्वाचे असते.\n\n"
                "• **उपाययोजना**:\n"
                "  1. खुरपणी व कोळपणी करून वेळेवर तण काढावे.\n"
                "  2. आच्छादन (Mulching) पद्धतीचा वापर करावा.\n"
                "  3. पिकांची योग्य फेरपालट करावी."
            )
        else:
            return (
                "### Integrated Weed Management (IWM) Framework:\n\n"
                "• **Direct Answer**: The Critical Period of Weed Competition (CPWC) spans the first 20–45 days post-emergence. Unchecked weeds usurp 30–50% of applied fertilizers and water during this window.\n\n"
                "• **Integrated Tactics**:\n"
                "  1. **Mechanical/Cultural**: Perform manual weeding or mechanical intercultural hoeing at 20 and 40 days after sowing.\n"
                "  2. **Mulching**: Organic straw mulch (5 t/ha) or 25-micron black poly-mulch suppresses weed seed germination via photo-exclusion.\n"
                "  3. **Competitive Crop Canopy**: Ensure optimal plant spacing and dense initial stands to naturally smother emerging weeds."
            )

    # General organic farming response
    if lang == "hi":
        return (
            "### जैविक खेती और प्राकृतिक पोषण (Organic Farming Practices):\n\n"
            "• **सीधा उत्तर**: रासायनिक उर्वरकों और कीटनाशकों की जगह प्राकृतिक संसाधनों से खेती करना जैविक खेती है।\n\n"
            "• **मुख्य जैविक घटक**:\n"
            "  1. **जीवामृत**: 10 किग्रा देसी गाय का गोबर + 10 लीटर गोमूत्र + 2 किग्रा गुड़ + 2 किग्रा बेसन + मुट्ठी भर खेत की मिट्टी। 48 घंटे बाद पानी के साथ सिंचाई में दें।\n"
            "  2. **नीम अर्क**: 5 किग्रा नीम की पत्तियां उबालकर 100 लीटर पानी में मिलाकर प्राकृतिक कीटनाशक बनाएं।\n"
            "  3. **वर्मीकम्पोस्ट (केंचुआ खाद)**: मिट्टी की संरचना और जल धारण क्षमता बढ़ाने के लिए सर्वोत्तम।"
        )
    elif lang == "kn":
        return (
            "### ಸಾವಯವ ಕೃಷಿ ಮತ್ತು ನೈಸರ್ಗಿಕ ವಿಧಾನಗಳು (Organic Farming):\n\n"
            "• **ಪ್ರಮುಖ ಅಂಶಗಳು**:\n"
            "  - **ಜೀವಾಮೃತ**: ಹಸುವಿನ ಸಗಣಿ, ಗೋಮೂತ್ರ, ಬೆಲ್ಲ ಮತ್ತು ದ್ವಿದಳ ಧಾನ್ಯದ ಹಿಟ್ಟಿನಿಂದ ತಯಾರಿಸಿ ಮಣ್ಣಿಗೆ ನೀಡಿ.\n"
            "  - **ಬೇವಿನ ಕಷಾಯ**: ಕೀಟ ನಿಯಂತ್ರಣಕ್ಕೆ ನೈಸರ್ಗಿಕ ಔಷಧ.\n"
            "  - **ಎರೆಹುಳು ಗೊಬ್ಬರ**: ಮಣ್ಣಿನ ಫಲವತ್ತತೆ ಹೆಚ್ಚಿಸಲು ಉತ್ತಮ."
        )
    elif lang == "mr":
        return (
            "### सेंद्रिय शेती आणि नैसर्गिक कीड नियंत्रण:\n\n"
            "• **महत्त्वाचे घटक**:\n"
            "  1. **जीवामृत**: देशी गाईचे शेण, गोमूत्र, गूळ व डाळीचे पीठ यांपासून जीवामृत तयार करून सिंचनातून द्यावे.\n"
            "  2. **निंबोळी अर्क / दशपर्णी अर्क**: किडींच्या नैसर्गिक नियंत्रणासाठी उत्तम.\n"
            "  3. **गांडूळ खत**: जमिनीतील सेंद्रिय कर्ब वाढवण्यासाठी सर्वोत्तम."
        )
    else:
        return (
            "### Agro-Ecological & Organic Farming Practices:\n\n"
            "• **Direct Answer**: Synergizes biological inputs, crop residue recycling, and bio-inoculants to cultivate resilient crops without synthetic chemical degradation.\n\n"
            "• **Core Bio-Formulations**:\n"
            "  1. **Jeevamrut**: Ferment 10 kg indigenous cow dung + 10 L cow urine + 2 kg jaggery + 2 kg pulse flour + handful of virgin farm soil in 200 L water for 48 hours; apply via irrigation.\n  2. **Neem-Based Biopesticides**: Cold-pressed Neem oil (1500 ppm) or Dashaparni ark as broad-spectrum repellents.\n  3. **Vermicompost**: Improves soil microbial biomass, organic carbon, and aggregate porosity."
        )


# ─── 4. Universal Follow-Up Contextual Handler ─────────────────────────────────

def generate_contextual_followup_response(
    ctx: AgriculturalContext,
    query: str,
    lang: str,
    parent_intent: str,
) -> str:
    """
    Generates targeted follow-up responses based on user's follow-up intent:
    EXPLAIN, WHY, HOW, NEXT_STEPS, EXAMPLES, ADVANTAGES, DISADVANTAGES,
    PREVENTION, TIMING, SAFETY, or SIMPLE.
    """
    f_type = ctx.follow_up_type or "EXPLAIN"

    # Context title formulation with clean localized display names
    raw_subject = ctx.disease_or_pest or ctx.nutrient_or_fertilizer or ctx.soil_type_or_ph or ctx.irrigation_type or ctx.crop or parent_intent
    subject = get_entity_display_name(raw_subject, lang)

    # 1. SIMPLE WORDS
    if f_type == "SIMPLE":
        if lang == "hi":
            return (
                f"### सरल शब्दों में समझें ({subject}):\n\n"
                "1. **मूल बात**: पौधे को स्वस्थ रखने के लिए सही समय पर सही खुराक और उचित पानी जरूरी है।\n"
                "2. **क्या करें**: अधिक यूरिया या दवा डालने से बचें। पहले मिट्टी या पौधे के लक्षण देखें।\n"
                "3. **मुख्य सलाह**: जब जरूरत हो तभी खाद या पानी दें। कोई भी समस्या दिखने पर CropSense AI के संबंधित टूल की मदद लें।"
            )
        elif lang == "kn":
            return (
                f"### ಸರಳ ಭಾಷೆಯಲ್ಲಿ ({subject}):\n\n"
                "1. **ಮುಖ್ಯ ವಿಷಯ**: ಬೆಳೆಗೆ ಸರಿಯಾದ ಸಮಯದಲ್ಲಿ ಸರಿಯಾದ ಪ್ರಮಾಣದಲ್ಲಿ ಗೊಬ್ಬರ ಮತ್ತು ನೀರು ಕೊಡುವುದು ಮುಖ್ಯ.\n"
                "2. **ಏನು ಮಾಡಬೇಕು**: ಅತಿಯಾದ ರಾಸಾಯನಿಕ ಬಳಸಬೇಡಿ, ಮಣ್ಣಿನ ಪರೀಕ್ಷೆ ಮಾಡಿಸಿ.\n"
                "3. **ಸಲಹೆ**: ಸಮಸ್ಯೆ ಬಂದಾಗ CropSense AI ನ ಸೂಕ್ತ ಸಾಧನವನ್ನು ಬಳಸಿ."
            )
        elif lang == "mr":
            return (
                f"### अगदी सोप्या भाषेत सांगावे तर ({subject}):\n\n"
                "1. **मुख्य मुद्दा**: पिकाला योग्य वेळी योग्य प्रमाणात खत आणि पाणी देणे आवश्यक आहे.\n"
                "2. **काय करावे**: जास्त रासायनिक खते टाकणे टाळा, आधी माती परीक्षण करा.\n"
                "3. **सल्ला**: आवश्यकतेनुसारच फवारणी करा आणि CropSense AI साधनांचा वापर करा."
            )
        else:
            return (
                f"### In Simple Words ({subject}):\n\n"
                "1. **Core Concept**: Plants need balanced food, water, and care at the right time—neither too much nor too little.\n"
                "2. **What to Do**: Avoid overusing chemical fertilizers like sole Urea. Inspect plant leaves and soil moisture before taking action.\n"
                "3. **Bottom Line**: Follow recommended practices and consult CropSense AI tools for specific verification."
            )

    # 2. ADVANTAGES
    if f_type == "ADVANTAGES":
        if lang == "hi":
            return (
                f"### इसके मुख्य फायदे (Advantages of {subject}):\n\n"
                "• **बेहतर उपज**: फसल को सही पोषण और सुरक्षा मिलने से पैदावार 15–30% तक बढ़ जाती है।\n"
                "• **लागत में कमी**: गैर-जरूरी खाद और कीटनाशकों का अंधाधुंध खर्च बचता है।\n"
                "• **मिट्टी और पर्यावरण की सुरक्षा**: मिट्टी की जैविक शक्ति बनी रहती है और जल स्रोत प्रदूषित नहीं होते।\n"
                "• **गुणवत्तापूर्ण दाना/फल**: फसल का रंग, चमक और भंडारण क्षमता बेहतर होती है।"
            )
        elif lang == "kn":
            return (
                f"### ಇದರ ಮುಖ್ಯ ಪ್ರಯೋಜನಗಳು (Advantages):\n\n"
                "• **ಹೆಚ್ಚಿದ ಇಳುವರಿ**: ಬೆಳೆಯ ಗುಣಮಟ್ಟ ಮತ್ತು ಉತ್ಪಾದನೆ ಹೆಚ್ಚುತ್ತದೆ.\n"
                "• **ವೆಚ್ಚ ಉಳಿತಾಯ**: ಅನಗತ್ಯ ಗೊಬ್ಬರ ಮತ್ತು ಕೀಟನಾಶಕಗಳ ಖರ್ಚು ಉಳಿಯುತ್ತದೆ.\n"
                "• **ಮಣ್ಣಿನ ಆರೋಗ್ಯ**: ಮಣ್ಣಿನ ಫಲವತ್ತತೆ ದೀರ್ಘಕಾಲದವರೆಗೆ ಕಾಪಾಡಲ್ಪಡುತ್ತದೆ."
            )
        elif lang == "mr":
            return (
                f"### याचे मुख्य फायदे (Advantages):\n\n"
                "• **उत्पादनात वाढ**: योग्य व्यवस्थापनामुळे पिकाचे उत्पादन १५ ते २५ टक्क्यांनी वाढते.\n"
                "• **खर्चात बचत**: रासायनिक खतांचा व औषधांचा अवाजवी खर्च टळतो.\n"
                "• **जमिनीचा पोत सुधारतो**: जमिनीची सुपीकता दीर्घकाळ टिकून राहते."
            )
        else:
            return (
                f"### Key Agronomic Advantages of {subject.capitalize()}:\n\n"
                "• **Enhanced Yield Quality & Volume**: Balances vegetative growth with reproductive partitioning, boosting harvests by 15–25%.\n"
                "• **Input Cost Reduction**: Eliminates wasteful fertilizer overdosing and untargeted chemical applications.\n"
                "• **Sustained Soil & Crop Longevity**: Preserves soil microbial ecosystems and mitigates chronic chemical resistance."
            )

    # 3. DISADVANTAGES & RISKS
    if f_type == "DISADVANTAGES":
        if lang == "hi":
            return (
                f"### इसके संभावित नुकसान और सावधानियां (Risks & Limitations):\n\n"
                "• **अत्यधिक प्रयोग के दुष्परिणाम**: किसी भी खाद या कीटनाशक की अधिक मात्रा से पत्तियां झुलस सकती हैं और फसल गिर सकती है (Lodging)।\n"
                "• **असंतुलित पोषण का खतरा**: केवल एक तत्व (जैसे केवल यूरिया) देने से पौधे कीटों और बीमारियों के प्रति संवेदनशील हो जाते हैं।\n"
                "• **शुरुआती लागत**: कुछ तकनीकों (जैसे ड्रिप सिंचाई या मल्चिंग) में शुरुआत में पूंजी की आवश्यकता होती है।\n"
                "• **सावधानी**: हमेशा अनुशंसित मात्रा और सही तकनीक का ही पालन करें।"
            )
        elif lang == "kn":
            return (
                f"### ಸಂಭವನೀಯ ತೊಂದರೆಗಳು ಮತ್ತು ಮುನ್ನೆಚ್ಚರಿಕೆಗಳು:\n\n"
                "• **ಅತಿಯಾದ ಬಳಕೆಯ ಪರಿಣಾಮ**: ಅತಿಯಾದ ರಾಸಾಯನಿಕಗಳಿಂದ ಬೆಳೆ ಒಣಗಬಹುದು ಅಥವಾ ನೆಲಕಚ್ಚಬಹುದು.\n"
                "• **ಆರಂಭಿಕ ವೆಚ್ಚ**: ಕೆಲವು ಆಧುನಿಕ ಉಪಕರಣಗಳಿಗೆ ಆರಂಭಿಕ ಬಂಡವಾಳ ಬೇಕಾಗುತ್ತದೆ.\n"
                "• **ಮುನ್ನೆಚ್ಚರಿಕೆ**: ಯಾವಾಗಲೂ ಶಿಫಾರಸು ಮಾಡಿದ ಪ್ರಮಾಣವನ್ನು ಮಾತ್ರ ಅನುಸರಿಸಿ."
            )
        elif lang == "mr":
            return (
                f"### संभाव्य तोटे व धोके (Risks & Limitations):\n\n"
                "• **जास्त वापराचे दुष्परिणाम**: अति खतांमुळे पिके लोळतात आणि रोगांचा प्रादुर्भाव वाढतो.\n"
                "• **सुरुवातीचा खर्च**: काही आधुनिक पद्धतींमध्ये सुरुवातीला भांडवली खर्च जास्त असतो.\n"
                "• **काळजी**: खतांचा वापर नेहमी शिफारस केलेल्या प्रमाणानुसारच करावा."
            )
        else:
            return (
                f"### Potential Risks & Limitations ({subject.capitalize()}):\n\n"
                "• **Over-Application Phytotoxicity**: Excess nitrogen or chemical concentrations cause foliar scorching and vegetative lodging.\n"
                "• **Nutrient Antagonism**: Excess potassium can block magnesium and calcium uptake; excess phosphorus locks zinc.\n"
                "• **Economic Capital**: Certain technologies (e.g. drip, net-houses) require upfront capital investment and periodic maintenance."
            )

    # 4. HOW / PRACTICAL STEPS
    if f_type == "HOW":
        if lang == "hi":
            return (
                f"### इसे करने की व्यावहारिक विधि (How to implement {subject}):\n\n"
                "1. **पहला कदम (तैयारी)**: खेत का निरीक्षण करें और मिट्टी में नमी की जांच करें।\n"
                "2. **दूसरा कदम (मात्रा निर्धारण)**: मिट्टी परीक्षण रिपोर्ट या फसल अवस्था के अनुसार अनुशंसित मात्रा तौल लें।\n"
                "3. **तीसरा कदम (प्रयोग)**: धूप ढलने के बाद (सुबह या शाम) पौधों की जड़ों के पास या पत्तों पर समान रूप से छिड़काव करें।\n"
                "4. **चौथा कदम (निगरानी)**: अगले 3–5 दिनों में फसल के सुधार का अवलोकन करें।"
            )
        elif lang == "kn":
            return (
                f"### ಇದನ್ನು ಮಾಡುವ ಹಂತಗಳು (Steps):\n\n"
                "1. **ಸಿದ್ಧತೆ**: ಮಣ್ಣಿನ ತೇವಾಂಶ ಮತ್ತು ಬೆಳೆಯ ಸ್ಥಿತಿಯನ್ನು ಪರಿಶೀಲಿಸಿ.\n"
                "2. **ಪ್ರಮಾಣ**: ಶಿಫಾರಸು ಮಾಡಿದ ಪ್ರಮಾಣವನ್ನು ನಿಖರವಾಗಿ ಅಳೆಯಿರಿ.\n"
                "3. **ಬಳಕೆ**: ಮುಂಜಾನೆ ಅಥವಾ ಸಂಜೆ ತಂಪು ಹೊತ್ತಿನಲ್ಲಿ ಮಾತ್ರ ಸಿಂಪಡಿಸಿ ಅಥವಾ ಮಣ್ಣಿಗೆ ನೀಡಿ.\n"
                "4. **ವೀಕ್ಷಣೆ**: ಮುಂದಿನ 3–5 ದಿನಗಳಲ್ಲಿ ಫಲಿತಾಂಶವನ್ನು ಗಮನಿಸಿ."
            )
        elif lang == "mr":
            return (
                f"### प्रत्यक्ष कृती कशी करावी (How to do):\n\n"
                "1. **पहिली पायरी**: शेतातील पिकाची अवस्था व जमिनीतील ओलावा तपासा.\n"
                "2. **दुसरी पायरी**: शिफारशीत मात्रा तपासून घ्या.\n"
                "3. **तिसरी पायरी**: सकाळी किंवा संध्याकाळी शांत वातावरणात समान फवारणी किंवा खत द्यावे.\n"
                "4. **चौथी पायरी**: पुढील काही दिवसांत सुधारणा तपासावी."
            )
        else:
            return (
                f"### Step-by-Step Implementation Protocol ({subject.capitalize()}):\n\n"
                "1. **Step 1 (Assessment)**: Inspect active root-zone moisture and crop growth stage.\n"
                "2. **Step 2 (Calibration)**: Weigh precisely according to calibrated soil-test guidelines; never estimate by sight.\n"
                "3. **Step 3 (Application)**: Apply during low-evaporative windows (early morning 6–9 AM or late evening 4–7 PM).\n"
                "4. **Step 4 (Scouting)**: Re-scout treated plots at 72 hours and 7 days to record efficacy."
            )

    # 5. PREVENTION
    if f_type == "PREVENTION":
        if lang == "hi":
            return (
                f"### रोकथाम और बचाव के उपाय (Prevention of {subject}):\n\n"
                "• **प्रमाणित बीज**: हमेशा रोगरोधी प्रमाणित किस्मों का ही चयन करें।\n"
                "• **बीज शोधन**: बुवाई से पहले फफूंदनाशक या ट्राइकोडर्मा से बीज उपचार अवश्य करें।\n"
                "• **उचित दूरी**: पौधों के बीच पर्याप्त दूरी रखें ताकि हवा और धूप का संचार सही रहे।\n"
                "• **सफाई व फसल चक्र**: खेत से पुराने रोगी पौधों के अवशेष हटाकर नष्ट करें और फसल चक्र अपनाएं।"
            )
        elif lang == "kn":
            return (
                f"### ತಡೆಗಟ್ಟುವ ಕ್ರಮಗಳು (Prevention):\n\n"
                "• **ಪ್ರಮಾಣಿತ ಬೀಜ**: ರೋಗನಿರೋಧಕ ತಳಿಗಳನ್ನು ಬಳಸಿ.\n"
                "• **ಬೀಜೋಪಚಾರ**: ಬಿತ್ತನೆಗೆ ಮುನ್ನ ಬೀಜೋಪಚಾರ ಕಡ್ಡಾಯವಾಗಿ ಮಾಡಿ.\n"
                "• **ಅಂತರ ಕಾಪಾಡಿ**: ಸಸಿಗಳ ನಡುವೆ ಗಾಳಿ-ಬೆಳಕು ಆಡುವಂತೆ ಸೂಕ್ತ ಅಂತರವಿರಲಿ.\n"
                "• **ನೈರ್ಮಲ್ಯ**: ರೋಗಪೀಡಿತ ಗಿಡಗಳನ್ನು ತಕ್ಷಣ ಕಿತ್ತು ನಾಶಪಡಿಸಿ."
            )
        elif lang == "mr":
            return (
                f"### प्रतिबंधात्मक उपाय (Prevention):\n\n"
                "• **प्रमाणित बियाणे**: रोगप्रतिकारक वाणांची निवड करा.\n"
                "• **बीजप्रक्रिया**: पेरणीपूर्वी बुरशीनाशक किंवा ट्रायकोडर्माने बीजप्रक्रिया करा.\n"
                "• **योग्य अंतर**: पिकांमध्ये हवा आणि सूर्यप्रकाश खेळता राहील असे अंतर ठेवा.\n"
                "• **स्वच्छता**: रोगट झाडे शेतातून उपटून नष्ट करा."
            )
        else:
            return (
                f"### Prophylactic & Preventive Measures ({subject.capitalize()}):\n\n"
                "• **Certified Resilient Genetics**: Select varieties certified against endemic strains.\n"
                "• **Seed Inoculation**: Conduct compulsory bio-fungicide seed treatment (*Trichoderma* or Thiram).\n"
                "• **Canopy Aeration**: Maintain optimum row-to-row spacing to avert moist stagnant microclimates.\n"
                "• **Field Sanitation**: Remove and destroy crop residues harboring overwintering spores or pupae."
            )

    # 6. TIMING & APPLICATION WINDOW
    if f_type == "TIMING":
        if lang == "hi":
            return (
                f"### प्रयोग करने का सही समय और मौसम (Timing for {subject}):\n\n"
                "• **दिन का समय**: सुबह 7 से 10 बजे के बीच या शाम को 4 बजे के बाद (कड़क धूप में छिड़काव न करें)।\n"
                "• **फसल की अवस्था**: प्रारंभिक वानस्पतिक वृद्धि अथवा फूल आने से पूर्व का समय सबसे उपयुक्त होता है।\n"
                "• **मौसम की स्थिति**: हवा की गति 15 किमी/घंटे से कम हो और अगले 24 घंटों में बारिश की संभावना न हो।"
            )
        elif lang == "kn":
            return (
                f"### ಬಳಸಲು ಸೂಕ್ತ ಸಮಯ (Optimal Timing):\n\n"
                "• **ಸಮಯ**: ಮುಂಜಾನೆ 7–10 ಗಂಟೆ ಅಥವಾ ಸಂಜೆ 4 ಗಂಟೆಯ ನಂತರ.\n"
                "• **ಬೆಳೆಯ ಹಂತ**: ಸಸಿ ಬೆಳೆಯುವ ಹಂತ ಅಥವಾ ಹೂವಾಡುವ ಮುನ್ನ.\n"
                "• **ಹವಾಮಾನ**: ಮಳೆ ಬರುವ ಮುನ್ಸೂಚನೆ ಇದ್ದಾಗ ಸಿಂಪಡಿಸಬೇಡಿ."
            )
        elif lang == "mr":
            return (
                f"### वापरण्याची योग्य वेळ (Timing):\n\n"
                "• **वेळ**: सकाळी ७ ते १० किंवा संध्याकाळी ४ नंतर, कडक उन्हात फवारणी करू नका.\n"
                "• **हवामान**: पाऊस येणार नसेल आणि वाऱ्याचा वेग शांत असेल तेव्हाच फवारणी करावी."
            )
        else:
            return (
                f"### Optimal Timing & Meteorological Window ({subject.capitalize()}):\n\n"
                "• **Diurnal Window**: Apply between 06:30–09:30 AM or after 04:30 PM to optimize stomatal intake and avoid UV degradation.\n"
                "• **Phenological Stage**: Best executed during active tillering or pre-flowering vegetative development.\n"
                "• **Weather Conditions**: Zero rain forecast for the subsequent 24–48 hours and wind speeds <12 km/h."
            )

    # 7. SAFETY
    if f_type == "SAFETY":
        if lang == "hi":
            return (
                f"### सुरक्षा सावधानियां (Safety Precautions for {subject}):\n\n"
                "• **व्यक्तिगत सुरक्षा (PPE)**: कीटनाशक का घोल बनाते व छिड़काव करते समय मास्क, सुरक्षा चश्मा, दस्ताने और पूरी आस्तीन के कपड़े अवश्य पहनें।\n"
                "• **हवा की दिशा**: कभी भी हवा के विपरीत दिशा में छिड़काव न करें; हमेशा हवा के बहाव की दिशा में ही छिड़कें।\n"
                "• **कटाई पूर्व अंतराल (PHI)**: उत्पाद के लेबल पर दिए गए प्रतीक्षारत काल (Pre-Harvest Interval) का कड़ाई से पालन करें, ताकि उपज में रासायनिक अवशेष न रहें।\n"
                "• **सुरक्षित भंडारण**: सभी कृषि रसायनों को उनके मूल डिब्बों में, बंद ताले में बच्चों, पशुओं और खाद्य सामग्री से दूर रखें।"
            )
        elif lang == "kn":
            return (
                f"### ಸುರಕ್ಷತಾ ಕ್ರಮಗಳು (Safety Precautions):\n\n"
                "• **ರಕ್ಷಣೆ**: ಸಿಂಪಡಿಸುವಾಗ ಸೂಕ್ತ ಮಾಸ್ಕ್, ಕೈಗವಸು ಮತ್ತು ರಕ್ಷಣಾ ಉಡುಪುಗಳನ್ನು ಧರಿಸಿ.\n"
                "• **ಗಾಳಿಯ ದಿಕ್ಕು**: ಗಾಳಿಯ ವಿರುದ್ಧ ದಿಕ್ಕಿನಲ್ಲಿ ಎಂದಿಗೂ ಸಿಂಪಡಿಸಬೇಡಿ.\n"
                "• **ಕಟಾವಿನ ಅಂತರ (PHI)**: ಔಷಧದ ಲೇಬಲ್‌ನಲ್ಲಿ ಸೂಚಿಸಿದ ಕಟಾವು ಪೂರ್ವ ಕಾಯುವಿಕೆಯ ಅವಧಿಯನ್ನು ಕಡ್ಡಾಯವಾಗಿ ಪಾಲಿಸಿ.\n"
                "• **ಮುನ್ನೆಚ್ಚರಿಕೆ**: ಮಕ್ಕಳು, ಸಾಕುಪ್ರಾಣಿಗಳು ಮತ್ತು ಆಹಾರ ಪದಾರ್ಥಗಳಿಂದ ದೂರವಿಡಿ."
            )
        elif lang == "mr":
            return (
                f"### सुरक्षिततेची काळजी (Safety Precautions):\n\n"
                "• **संरक्षक साधने (PPE)**: फवारणीचे द्रावण तयार करताना व फवारताना मास्क, हातमोजे आणि संरक्षणात्मक कपडे वापरा.\n"
                "• **हवेची दिशा**: नेहमी वाऱ्याच्या दिशेने फवारणी करावी, वाऱ्याच्या विरुद्ध दिशेने कधीही फवारू नये.\n"
                "• **काढणीपूर्व प्रतीक्षा काळ (PHI)**: कीटकनाशक लेबलवर नमूद केलेल्या काढणीपूर्व प्रतीक्षा कालावधीचे तंतोतंत पालन करा.\n"
                "• **साठवणूक**: औषधे नेहमी मूळ वेष्टनात कुलूपबंद जागेत, लहान मुले, पाळीव प्राणी व धान्यापासून दूर ठेवा."
            )
        else:
            return (
                f"### Health & Field Safety Protocol ({subject.capitalize()}):\n\n"
                "• **Personal Protective Equipment (PPE)**: Wear chemical-resistant gloves, protective particulate mask/respirator, goggles, and protective outerwear during mixing and spraying.\n"
                "• **Wind Drift Management**: Spray in the direction of the wind; never spray against prevailing wind currents.\n"
                "• **Pre-Harvest Interval (PHI)**: Strictly observe the product label's registered withholding period before harvesting produce for consumption.\n"
                "• **Secure Storage**: Keep all agrochemical containers securely sealed and locked away from children, livestock, feed, and food storage."
            )

    # Default / EXPLAIN / WHY / NEXT_STEPS fallback
    if lang == "hi":
        return (
            f"### {subject.capitalize()} के संबंध में विस्तृत कृषि परामर्श:\n\n"
            "• **विस्तृत विवरण**: इस विषय पर निर्णय लेने से पहले पौधे की वर्तमान वृद्धि अवस्था और स्थानीय मौसम की स्थिति का विश्लेषण करें।\n"
            "• **व्यावहारिक सुझाव**: अपनी मिट्टी की स्थिति के अनुसार संतुलित कदम उठाएं।\n"
            "• **आगे क्या करें**: यदि आपके पास मिट्टी की जांच रिपोर्ट या खेत की फोटो है, तो उसे CropSense AI के संबंधित टूल में उपयोग करें।"
        )
    elif lang == "kn":
        return (
            f"### {subject.capitalize()} ಕುರಿತು ಹೆಚ್ಚಿನ ವಿವರಗಳು:\n\n"
            "• **ವಿವರಣೆ**: ಬೆಳೆಯ ಪ್ರಸ್ತುತ ಬೆಳವಣಿಗೆಯ ಹಂತ ಮತ್ತು ಮಣ್ಣಿನ ತೇವಾಂಶವನ್ನು ಗಮನಿಸಿ ಕ್ರಮ ಕೈಗೊಳ್ಳಿ.\n"
            "• **ಮುಂದಿನ ಹಂತ**: CropSense AI ನ ಸೂಕ್ತ ಪರಿಕರಗಳ ಮೂಲಕ ನಿಖರ ಲೆಕ್ಕಾಚಾರ ಪಡೆದುಕೊಳ್ಳಿ."
        )
    elif lang == "mr":
        return (
            f"### {subject.capitalize()} बद्दल सविस्तर माहिती:\n\n"
            "• **सविस्तर विश्लेषण**: पिकाची सद्यस्थिती आणि हवामानाचा अंदाज घेऊन पुढील पावले उचलावीत.\n"
            "• **सल्ला**: CropSense AI च्या योग्य साधनांचा वापर करून अधिक अचूक निर्णय घ्या."
        )
    else:
        return (
            f"### Comprehensive Agronomic Details on {subject.capitalize()}:\n\n"
            "• **In-Depth Agronomy**: Calibrate interventions against crop phenology, moisture availability, and ambient temperature.\n"
            "• **Recommended Action**: Refer to specific CropSense AI modules in the sidebar for localized empirical verification."
        )
