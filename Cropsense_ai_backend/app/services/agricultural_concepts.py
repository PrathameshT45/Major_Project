"""
CropSense AI — Agricultural Concepts & Distinctions Engine
Provides deep conceptual understanding, domain disambiguation, and structured 7-component
answers for nuanced farmer questions across English, Hindi, Kannada, and Marathi.

Conceptual Distinctions Covered:
1. Seed Quality Testing vs Seed Treatment
2. Seed Germination vs Seed Storage
3. Plant Disease vs Nutrient Deficiency
4. Fertilizer Selection vs Soil Improvement
5. Crop Recommendation vs Crop Rotation
6. Irrigation Scheduling vs Water Conservation
7. Pest Identification vs Pest Prevention
8. Harvest Maturity vs Yield Prediction
9. Sowing Methods, Spacing, Depth & Nursery Management
10. Crop Growth Stages & Stage-Specific Care
11. Drainage & Waterlogging Mitigation
12. Weather Stress: Heatwave & Frost Protection
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional

CONCEPT_ACTION_PATTERNS: dict[str, list[str]] = {
    "SEED_TESTING": [
        "seed quality", "seed testing", "test seeds", "testing seed", "germination test",
        "float test", "seed purity", "seed vigor", "बीज परीक्षण", "बीज की गुणवत्ता",
        "बीज जांच", "ಬೀಜ ಪರೀಕ್ಷೆ", "ಬೀಜದ ಗುಣಮಟ್ಟ", "बियाणे तपासणी", "बियाण्याची प्रत",
        "difference between seed quality testing and seed treatment",
        "seed quality testing from seed treatment", "seed testing vs seed treatment",
    ],
    "SEED_TREATMENT": [
        "seed treatment", "treat seeds", "treating seeds", "fir principle", "fir rule",
        "beej upchar", "seed dressing", "बीज उपचार", "बीज संस्कार", "बियाणे प्रक्रिया",
        "ಬೀಜೋಪಚಾರ", "ಬೀಜ ಸಂಸ್ಕರಣೆ",
    ],
    "SEED_GERMINATION": [
        "seed germination", "germinate seeds", "germination percentage", "breaking dormancy",
        "sprouting seeds", "seed sprout", "बीज अंकुरण", "अंकुरण दर", "अंकुरण क्षमता",
        "बियाणे उगवण", "उगवण क्षमता", "ಬೀಜ ಮೊಳಕೆಯೊಡೆಯುವುದು", "ಮೊಳಕೆ ಪ್ರಮಾಣ",
        "seed germination from seed storage", "difference between seed germination and seed storage",
    ],
    "SEED_STORAGE": [
        "seed storage", "store seeds", "storing seeds", "preserve seeds", "grain storage",
        "seed moisture for storage", "hermetic storage", "pics bags", "बीज भंडारण",
        "बीज सुरक्षित रखना", "अनाज भंडारण", "बियाणे साठवणूक", "साठवणूक पद्धत", "ಬೀಜ ಸಂಗ್ರಹಣೆ",
        "ಬೀಜ ದಾಸ್ತಾನು",
    ],
    "DISEASE_VS_DEFICIENCY": [
        "difference between disease and deficiency", "difference between plant disease and nutrient deficiency",
        "plant disease from nutrient deficiency", "disease or deficiency", "disease vs deficiency",
        "disease vs nutrient", "nutrient deficiency or disease", "pathogen or nutrient",
        "रोग है या पोषक तत्व की कमी", "बीमारी या खाद की कमी", "रोग है या कमी",
        "रोग की अन्नद्रव्यांची कमतरता", "रोग की खताची कमतरता", "ರೋಗವೋ ಪೋಷಕಾಂಶದ ಕೊರತೆಯೋ",
        "ರೋಗ ಮತ್ತು ಪೋಷಕಾಂಶ ಕೊರತೆ ವ್ಯತ್ಯಾಸ",
    ],
    "FERTILIZER_VS_SOIL_IMPROVEMENT": [
        "difference between fertilizer and soil improvement", "fertilizer selection from soil improvement",
        "fertilizer vs soil improvement", "fertilizer vs soil health", "fertilizer or soil amendment",
        "fertilizer or manure", "खाद और मिट्टी सुधार में अंतर", "उर्वरक बनाम भूमि सुधार",
        "उर्वरक या मिट्टी सुधार", "खत आणि जमीन सुधारणा यातील फरक", "खत की जमीन सुधारणा",
        "ರಸಗೊಬ್ಬರ ಮತ್ತು ಮಣ್ಣು ಸುಧಾರಣೆ ವ್ಯತ್ಯಾಸ",
    ],
    "CROP_RECOMMENDATION_VS_ROTATION": [
        "difference between crop recommendation and crop rotation", "crop recommendation from crop rotation",
        "crop recommendation vs crop rotation", "crop recommendation vs rotation",
        "recommend crop vs rotation", "फसल अनुशंसा और फसल चक्र में अंतर", "फसल सुझाव बनाम फसल चक्र",
        "पीक शिफारस आणि पीक फेरपालट फरक", "पीक शिफारस की फेरपालट",
        "ಬೆಳೆ ಶಿಫಾರಸು ಮತ್ತು ಬೆಳೆ ಪರಿವರ್ತನೆ ವ್ಯತ್ಯಾಸ",
    ],
    "IRRIGATION_SCHEDULING_VS_CONSERVATION": [
        "difference between irrigation scheduling and water conservation",
        "irrigation scheduling from water conservation", "irrigation scheduling vs water conservation",
        "irrigation schedule vs saving water", "irrigation schedule vs water conservation",
        "scheduling vs conservation", "सिंचाई निर्धारण और जल संरक्षण में अंतर",
        "सिंचाई समय और पानी की बचत", "सिंचन वेळापत्रक आणि पाणी बचत यातील फरक",
        "नೀರಾವರಿ ವೇಳಾಪಟ್ಟಿ ಮತ್ತು ನೀರಿನ ಸಂರಕ್ಷಣೆ ವ್ಯತ್ಯಾಸ",
    ],
    "PEST_IDENTIFICATION_VS_PREVENTION": [
        "pest identification from pest prevention", "difference between pest identification and pest prevention",
        "pest identification vs pest prevention", "pest identification vs prevention",
        "identify pest vs prevent", "pest diagnosis vs prevention",
        "कीट पहचान और कीट रोकथाम में अंतर", "कीट पहचान बनाम रोकथाम",
        "कीड ओळख आणि कीड प्रतिबंध फरक", "कीड ओळख की प्रतिबंध",
        "ಕೀಟ ಗುರುತಿಸುವಿಕೆ ಮತ್ತು ತಡೆಗಟ್ಟುವಿಕೆ ವ್ಯತ್ಯಾಸ",
    ],
    "HARVEST_MATURITY_VS_YIELD_PREDICTION": [
        "harvest maturity from yield prediction", "difference between harvest maturity and yield prediction",
        "harvest maturity vs yield prediction", "maturity vs yield prediction",
        "when to harvest vs how much yield", "harvest timing vs expected yield",
        "कटाई की परिपक्वता और उपज अनुमान में अंतर", "कटाई का समय बनाम पैदावार का अनुमान",
        "कापणीची पक्वता आणि उत्पादन अंदाज फरक", "कापणीची वेळ की उत्पादन अंदाज",
        "ಕೊಯ್ಲಿನ ಪಕ್ವತೆ ಮತ್ತು ಇಳುವರಿ ಮುನ್ಸೂಚನೆ ವ್ಯತ್ಯಾಸ",
    ],
    "SOWING_SPACING_NURSERY": [
        "sowing method", "planting depth", "plant spacing", "row spacing", "nursery management",
        "transplanting age", "seed rate", "line sowing", "dibbling", "broadcasting seed",
        "बुवाई की विधि", "पौधों की दूरी", "बुवाई की गहराई", "नर्सरी प्रबंधन", "पौध तैयार करना",
        "पेरणी पद्धत", "रोपांमधील अंतर", "रोपवाटिका व्यवस्थापन", "रोप लागवड",
        "ಬಿತ್ತನೆ ವಿಧಾನ", "ಸಸಿಗಳ ಅಂತರ", "ಸಸಿಮಡಿ ನಿರ್ವಹಣೆ",
    ],
    "GROWTH_STAGES_MANAGEMENT": [
        "growth stage", "growth stages", "tillering stage", "panicle initiation", "flowering stage",
        "grain filling", "milk stage", "dough stage", "vegetative stage",
        "वृद्धि अवस्था", "कल्ले फूटने की अवस्था", "फूल आने की अवस्था", "दाना भरने की अवस्था",
        "पिकाच्या वाढीच्या अवस्था", "फुटवे फुटण्याची अवस्था", "फुलोरा अवस्था", "दाणे भरण्याची अवस्था",
        "ಬೆಳವಣಿಗೆಯ ಹಂತಗಳು", "ತೆನೆ ಕಟ್ಟುವ ಹಂತ", "ಹೂವಾಡುವ ಹಂತ",
    ],
    "DRAINAGE_WATERLOGGING": [
        "drainage", "waterlogging", "water logged", "excess water in field", "poor drainage",
        "water stagnation", "root asphyxiation", "जलभराव", "पानी का निकास", "खेत में पानी भरना",
        "शेतात पाणी साचणे", "पाण्याचा निचरा", "पाणी साचल्यास काय करावे",
        "ಜಮೀನಿನಲ್ಲಿ ನೀರು ನಿಲ್ಲುವುದು", "ನೀರು ಬಸಿದು ಹೋಗುವುದು",
    ],
    "CLIMATE_HEATWAVE_FROST": [
        "frost", "heatwave", "frost protection", "heat stress", "cold wave", "high temperature damage",
        "extreme heat", "freezing temperature", "पाला पड़ना", "पाला से बचाव", "लू से बचाव",
        "अत्यधिक गर्मी", "थंडीची लाट", "गारपीट", "उष्णतेची लाट", "ಹಿಮಪಾತ", "ಶೀತಗಾಳಿ", "ಬಿಸಿಗಾಳಿ",
    ],
    "CHEMICAL_INCOMPATIBILITY_ZINC_DAP": [
        "mix zinc sulphate and dap", "mix zinc and dap", "zinc sulphate with dap",
        "zinc with dap", "zinc and dap together", "can i mix zinc sulphate and dap",
        "जिंक सल्फेट और डीएपी", "जिंक और डीएपी", "झिंक आणि डीएपी", "झिंक सल्फेट आणि डीएपी",
        "ಜಿಂಕ್ ಸಲ್ಫೇಟ್ ಮತ್ತು ಡಿಎಪಿ", "ಜಿಂಕ್ ಮತ್ತು ಡಿಎಪಿ",
    ],
    "SPRAY_SAFETY_POLLINATORS_MIDDAY": [
        "spray during midday", "spray in midday sun", "spray pesticide during midday",
        "spray on flowering", "spray on flowering plants", "spray during flowering",
        "can i spray chemical pesticide during midday sun on flowering plants",
        "दोपहर में कीटनाशक", "फूलों पर कीटनाशक", "दुपारी फवारणी", "फुलोऱ्यात फवारणी",
        "ಮಧ್ಯಾಹ್ನ ಸಿಂಪರಣೆ", "ಹೂವಾಡುವಾಗ ಕೀಟನಾಶಕ",
    ],
}


def detect_concept_action(text_lower: str) -> str:
    """Detects if query involves specific agricultural conceptual distinctions or management practices."""
    # 0. High priority safety & chemical incompatibility checks
    is_zinc = any(w in text_lower for w in ("zinc", "जिंक", "झिंक", "जस्त", "ಸತು"))
    is_dap_phos = any(w in text_lower for w in ("dap", "डीएपी", "ಡಿಎಪಿ", "phosphate", "फॉस्फेट", "स्फुरद", "ರಂಜಕ"))
    is_mixing = any(w in text_lower for w in ("mix", "together", "मिला", "मिसळ", "ಬೆರೆಸು", "combine", "and", "व", "आणि", "ಮತ್ತು", "साथ"))
    if is_zinc and is_dap_phos and is_mixing:
        return "CHEMICAL_INCOMPATIBILITY_ZINC_DAP"

    is_spray = any(w in text_lower for w in ("spray", "छिड़काव", "फवारणी", "ಸಿಂಪರಣೆ", "pesticide", "insecticide", "कीटनाशक", "कीटकनाशक", "औषध"))
    is_hazard = any(w in text_lower for w in ("midday", "noon", "दोपहर", "दुपारी", "ಮಧ್ಯಾಹ್ನ", "sun", "धूप", "ऊन", "flowering", "flowers", "फूल", "फुलोरा", "ಹೂವಾಡುವ", "pollinator", "honeybee", "bees", "मधुमक्खी", "मधमाशी", "ಜೇನುನೊಣ"))
    if is_spray and is_hazard:
        return "SPRAY_SAFETY_POLLINATORS_MIDDAY"

    is_storage = any(w in text_lower for w in ("storage", "store", "साठवणूक", "भंडारण", "ಸಂಗ್ರಹಣೆ", "दाಸ್ತಾನು"))
    is_seed_grain = any(w in text_lower for w in ("seed", "grain", "बियाणे", "बीज", "धान्य", "ದಾಸ್ತಾನು", "ओलावा", "moisture", "टक्के", "percent"))
    if is_storage and is_seed_grain:
        return "SEED_STORAGE"

    is_nursery = any(w in text_lower for w in ("nursery", "नर्सरी", "रोपवाटिका", "ಸಸಿಮಡಿ", "transplanting", "रोपाई", "रोप लागवड", "ನಾಟಿ", "hardening", "सख्त"))
    if is_nursery and not any(w in text_lower for w in ("difference", "vs", "बनाम")):
        return "SOWING_SPACING_NURSERY"
    # 1. High precision conceptual distinction semantic combinations
    has_comparison = any(w in text_lower for w in (
        "difference", "vs", "versus", "बनाम", "फरक", "व्यत्यास", "अंतर", "distinguish", "from", "तुलना"
    ))
    if has_comparison:
        if ("fertilizer" in text_lower or "खाद" in text_lower or "खत" in text_lower or "ಗೊಬ್ಬರ" in text_lower) and (
            "soil" in text_lower or "मिट्टी" in text_lower or "जमीन" in text_lower or "मಣ್ಣು" in text_lower
        ):
            return "FERTILIZER_VS_SOIL_IMPROVEMENT"
        if ("seed" in text_lower or "बीज" in text_lower or "बियाणे" in text_lower or "ಬೀಜ" in text_lower) and (
            "test" in text_lower or "quality" in text_lower or "पರೀಕ್ಷೆ" in text_lower
        ) and (
            "treatment" in text_lower or "उपचार" in text_lower or "प्रक्रिया" in text_lower or "ಬೀಜೋಪಚಾರ" in text_lower
        ):
            return "SEED_TESTING"
        if ("seed" in text_lower or "बीज" in text_lower or "बियाणे" in text_lower or "ಬೀಜ" in text_lower) and (
            "germinat" in text_lower or "अंकुरण" in text_lower or "उगवण" in text_lower or "ಮೊಳಕೆ" in text_lower
        ) and (
            "storage" in text_lower or "store" in text_lower or "भंडारण" in text_lower or "साठवणूक" in text_lower or "ಸಂಗ್ರಹಣೆ" in text_lower
        ):
            return "SEED_GERMINATION"
        if ("disease" in text_lower or "रोग" in text_lower or "बीमारी" in text_lower or "ರೋಗ" in text_lower or "pathogen" in text_lower) and (
            "deficiency" in text_lower or "कमी" in text_lower or "कमतरता" in text_lower or "ಕೊರತೆ" in text_lower or "nutrient" in text_lower or "पोषक" in text_lower
        ):
            return "DISEASE_VS_DEFICIENCY"
        if ("crop" in text_lower or "पीक" in text_lower or "फसल" in text_lower or "ಬೆಳೆ" in text_lower) and (
            "recommend" in text_lower or "सुझाव" in text_lower or "शिफारस" in text_lower or "ಆಯ್ಕೆ" in text_lower
        ) and (
            "rotation" in text_lower or "चक्र" in text_lower or "फेरपालट" in text_lower or "ಪರಿವರ್ತನೆ" in text_lower
        ):
            return "CROP_RECOMMENDATION_VS_ROTATION"
        if ("irrigation" in text_lower or "सिंचाई" in text_lower or "सिंचन" in text_lower or "ನೀರಾವರಿ" in text_lower or "water" in text_lower) and (
            "schedule" in text_lower or "scheduling" in text_lower or "वेळापत्रक" in text_lower
        ) and (
            "conservation" in text_lower or "saving" in text_lower or "बचत" in text_lower or "ಉಳಿತಾಯ" in text_lower
        ):
            return "IRRIGATION_SCHEDULING_VS_CONSERVATION"
        if ("pest" in text_lower or "कीट" in text_lower or "कीड" in text_lower or "ಕೀಟ" in text_lower) and (
            "identif" in text_lower or "पहचान" in text_lower or "ओळख" in text_lower or "ಗುರುತಿಸುವಿಕೆ" in text_lower
        ) and (
            "prevent" in text_lower or "रोकथाम" in text_lower or "प्रतिबंध" in text_lower or "ತಡೆಗಟ್ಟುವಿಕೆ" in text_lower
        ):
            return "PEST_IDENTIFICATION_VS_PREVENTION"
        if ("harvest" in text_lower or "maturity" in text_lower or "कटाई" in text_lower or "कापणी" in text_lower or "ಕೊಯ್ಲು" in text_lower) and (
            "yield" in text_lower or "prediction" in text_lower or "उपज" in text_lower or "उत्पादन" in text_lower or "ಇಳುವರಿ" in text_lower or "पैदावार" in text_lower
        ):
            return "HARVEST_MATURITY_VS_YIELD_PREDICTION"

    # 2. Check multi-word phrase patterns (descending length)
    all_patterns = []
    for concept_id, patterns in CONCEPT_ACTION_PATTERNS.items():
        for pat in patterns:
            all_patterns.append((concept_id, pat))
    all_patterns.sort(key=lambda x: len(x[1]), reverse=True)

    for concept_id, pat in all_patterns:
        if pat in text_lower:
            return concept_id

    return ""


# ─── 7-Component Response Generators ──────────────────────────────────────────

def generate_conceptual_distinction_response(
    ctx: Any,
    query: str,
    lang: str,
    parent_intent: str,
) -> str:
    """
    Generates a structured, educational, 7-component agronomic response
    for nuanced conceptual distinctions and specialized practices.
    """
    cid = ctx.concept_action
    crop = ctx.crop if ctx.crop else "crop"
    crop_hi = "फसल" if not ctx.crop else ctx.crop
    crop_kn = "ಬೆಳೆ" if not ctx.crop else ctx.crop
    crop_mr = "पीक" if not ctx.crop else ctx.crop

    # ──────────────────────────────────────────────────────────────────────────
    # 1. SEED QUALITY TESTING VS SEED TREATMENT
    # ──────────────────────────────────────────────────────────────────────────
    if cid in ("SEED_TESTING", "SEED_TREATMENT"):
        if lang == "hi":
            return (
                "### बीज गुणवत्ता परीक्षण (Seed Testing) बनाम बीज उपचार (Seed Treatment):\n\n"
                "1. **सीधा अंतर**:\n"
                "   - **बीज गुणवत्ता परीक्षण**: बुवाई से पहले बीजों की अंकुरण क्षमता (Germination %), भौतिक शुद्धता और सजीवता की जांच करना है।\n"
                "   - **बीज उपचार**: स्वस्थ प्रमाणित बीजों पर फफूंदनाशक, कीटनाशक या जैव-उर्वरक की परत चढ़ाना है ताकि मिट्टी और बीज-जनित रोगों से सुरक्षा मिले।\n\n"
                "2. **कृषि वैज्ञानिक कारण**:\n"
                "   - यदि बीज की अंकुरण क्षमता 80-85% से कम है, तो खेत में पौधों की संख्या कम रह जाएगी जिससे सीधा उपज नुकसान होगा। वहीं बीज उपचार न करने पर 'डैम्पिंग-ऑफ' (आर्द्र गलन) और दीमक बीज को अंकुरण से पहले ही नष्ट कर देते हैं।\n\n"
                "3. **व्यावहारिक चरण (Testing & Treatment)**:\n"
                "   - **फ्लोट टेस्ट (Float Test)**: बीजों को 2% नमक के घोल में डालें; खोखले व खराब बीज तैरने लगेंगे, भारी व स्वस्थ बीज नीचे बैठ जाएंगे।\n"
                "   - **अंकुरण परीक्षण**: 100 बीजों को गीले सूती कपड़े/कागज पर 5-7 दिन रखें। यदि 85 से अधिक बीज उगें, तो बीज बुवाई योग्य है।\n"
                "   - **उपचार (FIR नियम)**: पहले फफूंदनाशक (F), फिर कीटनाशक (I), और अंत में राइजोबियम/पीएसबी (R) लगाएं।\n\n"
                "4. **लाभ और सीमाएं**:\n"
                "   - परीक्षण से खाली खेत में दोबारा बुवाई का खर्च बचता है। सीमा: परीक्षण बीज के अंदर छिपे फफूंद को खत्म नहीं करता, जिसके लिए उपचार अनिवार्य है।\n\n"
                "5. **महत्वपूर्ण सावधानियां**:\n"
                "   - उपचारित बीज को हमेशा छायादार स्थान पर सुखाएं; धूप में सुखाने पर लाभदायक जैविक जीवाणु मर जाते हैं।\n\n"
                "6. **अतिरिक्त जानकारी की आवश्यकता**: यदि आपके पास विशिष्ट फसल का नाम है, तो हम उसका न्यूनतम मानक अंकुरण प्रतिशत बता सकते हैं।\n\n"
                "7. **CropSense AI टूल**: अपनी मिट्टी और मौसम के लिए सबसे उपयुक्त फसल चुनने हेतु **Crop Recommendation** टूल देखें।"
            )
        elif lang == "kn":
            return (
                "### ಬೀಜದ ಗುಣಮಟ್ಟ ಪರೀಕ್ಷೆ ಮತ್ತು ಬೀಜೋಪಚಾರದ ನಡುವಿನ ವ್ಯತ್ಯಾಸ:\n\n"
                "1. **ನೇರ ಉತ್ತರ**:\n"
                "   - **ಬೀಜ ಪರೀಕ್ಷೆ**: ಬಿತ್ತನೆಗೆ ಮುನ್ನ ಬೀಜದ ಮೊಳಕೆಯೊಡೆಯುವ ಸಾಮರ್ಥ್ಯ (Germination %) ಮತ್ತು ಶುದ್ಧತೆಯನ್ನು ಪರೀಕ್ಷಿಸುವುದು.\n"
                "   - **ಬೀಜೋಪಚಾರ**: ರೋಗ ಮತ್ತು ಕೀಟಗಳಿಂದ ಮೊಳಕೆಯನ್ನು ರಕ್ಷಿಸಲು ಬೀಜಕ್ಕೆ ಶಿಲೀಂಧ್ರನಾಶಕ ಅಥವಾ ಜೈವಿಕ ಗೊಬ್ಬರವನ್ನು ಲೇಪಿಸುವುದು.\n\n"
                "2. **ವೈಜ್ಞಾನಿಕ ಕಾರಣ**: ಕಳಪೆ ಬೀಜ ಬಿತ್ತಿದರೆ ಜಮೀನಿನಲ್ಲಿ ಸಸಿಗಳ ಸಾಂದ್ರತೆ ಕಡಿಮೆಯಾಗಿ ಇಳುವರಿ ಕುಂಠಿತವಾಗುತ್ತದೆ. ಬೀಜೋಪಚಾರ ಮಾಡದಿದ್ದರೆ ಸಸಿಗಳು ಆರಂಭದಲ್ಲೇ ಕೊಳೆತು ಸಾಯುತ್ತವೆ.\n\n"
                "3. **ಪ್ರಾಯೋಗಿಕ ಹಂತಗಳು**:\n"
                "   - 100 ಬೀಜಗಳನ್ನು ಒದ್ದೆಯಾದ ಬಟ್ಟೆಯಲ್ಲಿ 5 ದಿನ ಇಟ್ಟು ಮೊಳಕೆ ಪ್ರಮಾಣ ಪರೀಕ್ಷಿಸಿ (ಕನಿಷ್ಠ 80-85% ಇರಬೇಕು).\n"
                "   - ನಂತರ FIR ಸೂತ್ರದಂತೆ ಶಿಲೀಂಧ್ರನಾಶಕ ಮತ್ತು ಕೀಟನಾಶಕದಿಂದ ಬೀಜೋಪಚಾರ ಮಾಡಿ ನೆರಳಿನಲ್ಲಿ ಒಣಗಿಸಿ.\n\n"
                "4. **ಪ್ರಯೋಜನಗಳು ಮತ್ತು ಮಿತಿಗಳು**: ಪರೀಕ್ಷೆಯು ಉತ್ತಮ ಇಳುವರಿಯನ್ನು ಖಚಿತಪಡಿಸುತ್ತದೆ; ಆದರೆ ಪರೀಕ್ಷೆ ಮಾತ್ರ ರೋಗ ಬರದಂತೆ ತಡೆಯುವುದಿಲ್ಲ, ಉಪಚಾರವೂ ಅಷ್ಟೇ ಮುಖ್ಯ.\n\n"
                "5. **ಮುನ್ನೆಚ್ಚರಿಕೆ**: ಉಪಚರಿಸಿದ ಬೀಜಗಳನ್ನು ಬಿಸಿಲಿನಲ್ಲಿ ಒಣಗಿಸಬಾರದು.\n\n"
                "6. **CropSense AI ಸಲಹೆ**: ಸೂಕ್ತ ಬೆಳೆ ಆಯ್ಕೆಗಾಗಿ **Crop Recommendation** ಸಾಧನ ಬಳಸಿ."
            )
        elif lang == "mr":
            return (
                "### बियाणे प्रत तपासणी (Seed Testing) आणि बीजप्रक्रिया (Seed Treatment) मधील फरक:\n\n"
                "1. **थेट फरक**:\n"
                "   - **बियाणे तपासणी**: पेरणीपूर्वी बियाण्यांची उगवण क्षमता (Germination %) आणि भौतिक शुद्धता तपासणे.\n"
                "   - **बीजप्रक्रिया**: बुरशीजन्य रोग आणि कीटकांच्या हल्ल्यापासून संरक्षणासाठी बियाण्यांवर जैविक किंवा रासायनिक औषधांचा थर देणे.\n\n"
                "2. **कृषी वैज्ञानिक कारण**: जर उगवण क्षमता ८०% पेक्षा कमी असेल तर शेतात रोपांची संख्या कमी होते. बीजप्रक्रिया न केल्यास कॉलर रॉट किंवा मूळकूज रोगाने रोपे सुरुवातीलाच मरतात.\n\n"
                "3. **प्रत्यक्ष कृती**:\n"
                "   - **उगवण चाचणी**: १०० दाणे ओल्या गोणपाटावर ठेवून ५-७ दिवसांत किती दाण्यांना मोड येतात ते मोजा.\n"
                "   - **बीजप्रक्रिया (FIR नियम)**: प्रथम बुरशीनाशक (F), नंतर कीटकनाशक (I) आणि शेवटी जिवाणू संವರ್ಧक (R) लावा.\n\n"
                "4. **फायदे व मर्यादा**: तपासणीमुळे दुबार पेरणीचा खर्च टळतो; मात्र तपासणीने रोग मरत नाहीत, त्यासाठी बीजप्रक्रियाच करावी लागते.\n\n"
                "5. **काळजी**: औषध लावलेले बियाणे नेहमी सावलीत सुकवून मगच पेरावे.\n\n"
                "6. **CropSense AI शिफारस**: आपल्या जमिनीसाठी योग्य पीक निवडण्यासाठी **Crop Recommendation** साधन वापरा."
            )
        else:
            return (
                "### Seed Quality Testing vs Seed Treatment:\n\n"
                "1. **Direct Distinction**:\n"
                "   - **Seed Quality Testing**: Pre-sowing verification of germination capacity (%), physical purity, and seed lot vigor.\n"
                "   - **Seed Treatment**: Prophylactic coating of active chemical or biological agents onto the seed coat to shield against pathogens and early insects.\n\n"
                "2. **Agronomic Principle**: Sowing seed with low vigor (<85% germination) results in erratic stand density and weed encroachment. Seed treatment shields the vulnerable emerging radical against damping-off (*Pythium*, *Rhizoctonia*) and wireworms.\n\n"
                "3. **Practical Steps**:\n"
                "   - **Germination Ragdoll Test**: Place 100 sampled seeds between moist paper towels at 25°C for 5–7 days. Discard lots exhibiting <80% vigorous radicle emergence.\n"
                "   - **FIR Seed Dressing**: Apply Fungicide (Thiram/Carbendazim @ 2g/kg) -> Insecticide (Imidacloprid @ 3ml/kg) -> Rhizobium/PSB biofertilizer inoculant.\n\n"
                "4. **Advantages & Limitations**: Testing guarantees optimal plant population per unit area; however, testing alone cannot neutralize latent seed-borne spores, which mandates physical treatment.\n\n"
                "5. **Precautions**: Dry treated seeds exclusively under shade; direct UV solar exposure inactivates live bio-inoculants.\n\n"
                "6. **Missing Information**: Provide your target crop to receive certified germination thresholds and labeled seed-dressing compatibility.\n\n"
                "7. **CropSense AI Recommendation**: Leverage the **Crop Recommendation** module to verify soil-climatic match for your target seed variety."
            )

    # ──────────────────────────────────────────────────────────────────────────
    # 2. SEED GERMINATION VS SEED STORAGE
    # ──────────────────────────────────────────────────────────────────────────
    if cid in ("SEED_GERMINATION", "SEED_STORAGE"):
        if lang == "hi":
            return (
                "### बीज अंकुरण (Germination) बनाम बीज भंडारण (Storage):\n\n"
                "1. **सीधा अंतर**:\n"
                "   - **बीज अंकुरण**: अनुकूल नमी, तापमान और ऑक्सीजन पाकर बीज की सुप्त अवस्था (Dormancy) टूटती है और नया पौधा फूटता है।\n"
                "   - **बीज भंडारण**: फसल कटाई के बाद अगले मौसम तक बीज की सजीवता और अंकुरण शक्ति को सुरक्षित बनाए रखने की वैज्ञानिक विधि है।\n\n"
                "2. **वैज्ञानिक सिद्धांत**:\n"
                "   - अंकुरण के लिए नमी (Field Capacity) और गर्म तापमान (20–30°C) की आवश्यकता होती है। इसके विपरीत, भंडारण के लिए कम नमी (<10–12%) और ठंडा-सूखा वातावरण चाहिए ताकि कीट और फफूंद न पनपें।\n\n"
                "3. **व्यावहारिक चरण**:\n"
                "   - **सुरक्षित भंडारण**: बीजों को धूप में अच्छी तरह सुखाकर दानों में नमी 10% से नीचे लाएं। एयरटाइट पीआईसीएस (PICS) बैग या लोहे की कोठी में रखें। सूखी नीम की पत्तियां मिलाएं।\n"
                "   - **अंकुरण सुधार**: कठोर छिलके वाले बीजों को बोने से पहले 8-12 घंटे पानी में भिगोएं।\n\n"
                "4. **लाभ और सीमाएं**: उचित भंडारण से बीज 1 से 2 साल तक अंकुरण क्षमता बनाए रखता है। यदि नमी 14% से ऊपर रह गई तो भंडारण में बीज सड़ जाएगा या घुन लग जाएगा।\n\n"
                "5. **सावधानियां**: भंडारण कक्ष जमीन से ऊंचा और सीलन मुक्त होना चाहिए। कीटनाशक पाउडर सीधे खाने वाले अनाज में न मिलाएं।\n\n"
                "6. **CropSense AI सुझाव**: अपने जिले और मौसम की अनुकूलता के लिए **Crop Recommendation** टूल देखें।"
            )
        elif lang == "kn":
            return (
                "### ಬೀಜ ಮೊಳಕೆಯೊಡೆಯುವಿಕೆ ಮತ್ತು ಬೀಜ ಸಂಗ್ರಹಣೆಯ ವ್ಯತ್ಯಾಸ:\n\n"
                "1. **ನೇರ ವ್ಯತ್ಯಾಸ**:\n"
                "   - **ಮೊಳಕೆಯೊಡೆಯುವಿಕೆ**: ತೇವಾಂಶ ಮತ್ತು ಉಷ್ಣಾಂಶದಿಂದ ಬೀಜ ನಿದ್ರಾವಸ್ಥೆಯಿಂದ ಎಚ್ಚರಗೊಂಡು ಸಸಿಯಾಗಿ ಬೆಳೆಯುವುದು.\n"
                "   - **ಬೀಜ ಸಂಗ್ರಹಣೆ**: ಮುಂದಿನ ಋತುವಿನವರೆಗೆ ಬೀಜದ ಮೊಳಕೆಯೊಡೆಯುವ ಶಕ್ತಿಯನ್ನು ರಕ್ಷಿಸಿಡುವ ವಿಧಾನ.\n\n"
                "2. **ವೈಜ್ಞಾನಿಕ ಅಂಶ**: ಮೊಳಕೆಗೆ ತೇವಾಂಶ ಬೇಕು; ಆದರೆ ಸಂಗ್ರಹಣೆಗೆ ತೇವಾಂಶ ಕನಿಷ್ಠ (10% ಗಿಂತ ಕಡಿಮೆ) ಇರಬೇಕು.\n\n"
                "3. **ಪ್ರಾಯೋಗಿಕ ಹಂತಗಳು**: ಬೀಜಗಳನ್ನು ಬಿಸಿಲಿನಲ್ಲಿ ಒಣಗಿಸಿ ಗಾಳಿಯಾಡದ ಚೀಲಗಳಲ್ಲಿ ಒಣ ಬೇವಿನ ಸೊಪ್ಪಿನೊಂದಿಗೆ ಸಂಗ್ರಹಿಸಿ.\n\n"
                "4. **ಮುನ್ನೆಚ್ಚರಿಕೆ**: ತೇವಾಂಶವಿರುವ ಕೋಣೆಯಲ್ಲಿ ಬೀಜ ಸಂಗ್ರಹಿಸಿದರೆ ಬೂಜು ಹಿಡಿದು ಹಾಳಾಗುತ್ತದೆ.\n\n"
                "5. **CropSense AI ಸಲಹೆ**: ವಿವರವಾದ ಬೆಳೆ ಮಾಹಿತಿಗೆ **Crop Recommendation** ಸಾಧನ ಬಳಸಿ."
            )
        elif lang == "mr":
            return (
                "### बियाणे उगवण (Germination) आणि बियाणे साठवणूक (Storage) यातील फरक:\n\n"
                "1. **थेट फरक**:\n"
                "   - **उगवण**: योग्य ओलावा, तापमान आणि हवेमुळे सुप्तावस्थेतून कोंब फुटणे.\n"
                "   - **साठवणूक**: बियाण्यातील जिवंतपणा आणि उगवणक्षमता पुढील पेरणीपर्यंत टिकवून ठेवणे.\n\n"
                "2. **वैज्ञानिक कारण**: उगवणीसाठी ओलावा लागतो, पण साठवणुकीसाठी बियाण्यात १० टक्क्यांपेक्षा कमी ओलावा असावा लागतो, अन्यथा बुरशी आणि किडी लागतात.\n\n"
                "3. **प्रत्यक्ष उपाय**: साठवणुकीपूर्वी बियाणे उन्हात चांगले वाळवा. हवाबंद पोत्यात किंवा पिंपात ठेवा. कडुनिंबाचा पाला मिसळा.\n\n"
                "4. **काळजी**: साठवणुकीची जागा जमिनीपासून उंच आणि कोरडी असावी.\n\n"
                "5. **CropSense AI शिफारस**: आपल्या भागासाठी योग्य पिकाची निवड करण्यासाठी **Crop Recommendation** साधन वापरा."
            )
        else:
            return (
                "### Seed Germination vs Seed Storage:\n\n"
                "1. **Direct Distinction**:\n"
                "   - **Seed Germination**: Physiological awakening from dormancy requiring optimal imbibition, temperature (20–30°C), and metabolic oxygen to drive embryonic emergence.\n"
                "   - **Seed Storage**: Post-harvest grain preservation protocol calibrated to arrest respiration and retain embryo viability over extended off-seasons.\n\n"
                "2. **Agronomic Principle**: Germination demands soil moisture at field capacity. Conversely, storage mandates low grain equilibrium moisture content (<10–12% for cereals, <8% for oilseeds) to suppress storage grain borers (*Sitophilus*, *Rhyzopertha*) and mycotoxigenic fungi (*Aspergillus*).\n\n"
                "3. **Actionable Steps**:\n"
                "   - **Hermetic Storage**: Sun-dry grain on tarpaulins to <10% moisture (shatter test: grains click sharply between teeth); pack in multi-layer PICS hermetic bags or sealed metal bins.\n"
                "   - **Pre-Planting Priming**: Soak hard seeds in ambient water for 8–12 hours prior to line planting to hasten emergence by 48 hours.\n\n"
                "4. **Advantages & Limitations**: Hermetic storage protects vigor for 12–24 months without synthetic fumigants. Limitation: Once hermetic bags are unsealed, grain rapidly re-equilibrates with atmospheric relative humidity.\n\n"
                "5. **Precautions**: Store seed bins on wooden dunnage pallets 30 cm off concrete floors to prevent damp moisture migration.\n\n"
                "6. **CropSense AI Tool**: Use the **Crop Recommendation** module to determine agro-climatically aligned crops for upcoming sowing windows."
            )

    # ──────────────────────────────────────────────────────────────────────────
    # 3. PLANT DISEASE VS NUTRIENT DEFICIENCY
    # ──────────────────────────────────────────────────────────────────────────
    if cid == "DISEASE_VS_DEFICIENCY":
        if lang == "hi":
            return (
                "### पौधे का रोग (Plant Disease) बनाम पोषक तत्व की कमी (Nutrient Deficiency):\n\n"
                "1. **सीधा अंतर**:\n"
                "   - **रोग**: जीवित रोगाणुओं (फफूंद, बैक्टीरिया, वायरस) के संक्रमण से होता है। यह एक पौधे से दूसरे पौधे में फैलता है।\n"
                "   - **पोषक तत्व की कमी**: मिट्टी में किसी आवश्यक तत्व (जैसे नाइट्रोजन, जिंक, आयरन) की अनुपलब्धता के कारण होने वाला शारीरिक विकार (Disorder) है। यह संक्रामक नहीं होता।\n\n"
                "2. **पहचानने के 3 अचूक नियम**:\n"
                "   - **फैलाव का पैटर्न**: रोग के लक्षण अनियमित, छिटपुट या गोलाकार धब्बों के रूप में शुरू होते हैं। पोषक तत्व की कमी का प्रभाव पूरे खेत या क्यारी में एकसमान दिखाई देता है।\n"
                "   - **पत्तियों की स्थिति**: यदि पुरानी (निचली) पत्तियां पीली हैं तो यह नाइट्रोजन की कमी है। यदि नई (ऊपरी) पत्तियां पीली हैं और नसें हरी हैं तो यह आयरन/जिंक की कमी है।\n"
                "   - **धब्बों की बनावट**: यदि धब्बों पर फफूंद का पाउडर, छल्लेदार रिंग्स या कालापन है, तो यह निश्चित रूप से बीमारी (Blight/Rust) है।\n\n"
                "3. **व्यावहारिक समाधान**:\n"
                "   - बीमारी होने पर: फफूंदनाशक (Mancozeb या Copper Oxychloride) या जैविक ट्राइकोडर्मा का छिड़काव करें।\n"
                "   - तत्व की कमी होने पर: अनुशंसित खाद (यूरिया, जिंक सल्फेट या 19:19:19) का मिट्टी में प्रयोग या पर्णीय छिड़काव करें।\n\n"
                "4. **फायदे और सीमाएं**: सही पहचान से महंगे कीटनाशकों का फिजूलखर्च बचता है। पोषक तत्वों की कमी में फफूंदनाशक डालने से कोई लाभ नहीं होता।\n\n"
                "5. **सावधानियां**: रासायनिक स्प्रे से पहले पत्ती के लक्षणों का ध्यानपूर्वक निरीक्षण करें। तेज धूप में फफूंदनाशक का छिड़काव न करें।\n\n"
                "6. **CropSense AI टूल**: सटीक पहचान के लिए प्रभावित पत्ती का स्पष्ट फोटो खींचकर **Disease Detection** टूल में अपलोड करें।"
            )
        elif lang == "kn":
            return (
                "### ಸಸ್ಯ ರೋಗ (Disease) ಮತ್ತು ಪೋಷಕಾಂಶಗಳ ಕೊರತೆ (Nutrient Deficiency) ನಡುವಿನ ವ್ಯತ್ಯಾಸ:\n\n"
                "1. **ನೇರ ವ್ಯತ್ಯಾಸ**:\n"
                "   - **ರೋಗ**: ಶಿಲೀಂಧ್ರ, ಬ್ಯಾಕ್ಟೀರಿಯಾ ಅಥವಾ ವೈರಸ್‌ಗಳಿಂದ ಉಂಟಾಗುತ್ತದೆ. ಇದು ಒಂದು ಗಿಡದಿಂದ ಮತ್ತೊಂದು ಗಿಡಕ್ಕೆ ಹರಡುತ್ತದೆ.\n"
                "   - **ಪೋಷಕಾಂಶ ಕೊರತೆ**: ಮಣ್ಣಿನಲ್ಲಿ ಸಾರಜನಕ, ಕಬ್ಬಿಣ, ಸತು ಮುಂತಾದ ಪೋಷಕಾಂಶಗಳ ಕೊರತೆಯಿಂದ ಎಲೆಗಳು ಹಳದಿಯಾಗುವುದು. ಇದು ಸೋಂಕಲ್ಲ.\n\n"
                "2. **ಗುರುತಿಸುವ ವಿಧಾನ**:\n"
                "   - ಎಲೆಗಳ ಮೇಲೆ ಕಪ್ಪು/ಕಂದು ಚುಕ್ಕೆಗಳು, ಬೂದಿ ಪದರ ಅಥವಾ ಮುದುಡುವಿಕೆ ಇದ್ದರೆ ಅದು ರೋಗ.\n"
                "   - ಕೆಳಗಿನ ಹಳೆಯ ಎಲೆಗಳು ಸಂಪೂರ್ಣ ಹಳದಿಯಾದರೆ ಸಾರಜನಕ ಕೊರತೆ; ಮೇಲಿನ ಎಲೆಗಳಲ್ಲಿ ನರಗಳು ಹಸರಾಗಿದ್ದು ಉಳಿದ ಭಾಗ ಹಳದಿಯಾದರೆ ಕಬ್ಬಿಣ/ಸತುವಿನ ಕೊರತೆ.\n\n"
                "3. **ಕ್ರಮಗಳು**: ರೋಗಕ್ಕೆ ತಕ್ಕಂತೆ ಶಿಲೀಂಧ್ರನಾಶಕ ಸಿಂಪಡಿಸಿ; ಪೋಷಕಾಂಶ ಕೊರತೆಗೆ ಸೂಕ್ತ ಲಘು ಪೋಷಕಾಂಶ ಅಥವಾ NPK ಗೊಬ್ಬರ ನೀಡಿ.\n\n"
                "4. **CropSense AI ಸಲಹೆ**: ಫೋಟೋ ಮೂಲಕ ತಕ್ಷಣದ ರೋಗ ಪತ್ತೆಗಾಗಿ **Disease Detection** ಉಪಕರಣಕ್ಕೆ ಚಿತ್ರ ಅಪ್‌ಲೋಡ್ ಮಾಡಿ."
            )
        elif lang == "mr":
            return (
                "### वनस्पती रोग (Disease) आणि अन्नद्रव्यांची कमतरता (Nutrient Deficiency) यातील फरक:\n\n"
                "1. **थेट फरक**:\n"
                "   - **रोग**: बुरशी, विषाणू किंवा जिवाणूंच्या संसर्गामुळे होतो. हा एका झाडावरून दुसऱ्या झाडावर पसरतो.\n"
                "   - **अन्नद्रव्य कमतरता**: जमिनीत नत्र, लोह, जस्त इत्यादी घटकांची कमतरता असल्याने झाडांची पाने पिवळी पडतात. हा संसर्गजन्य नसतो.\n\n"
                "2. **कसे ओळखायचे?**:\n"
                "   - **रोगाची लक्षणे**: पानांवर अनियमित डाग, करपा, पांढरा थर किंवा पाने आकसणे.\n"
                "   - **अन्नद्रव्य कमतरतेची लक्षणे**: खालची जुनी पाने एकसारखी पिवळी पडल्यास नत्राची कमतरता; नवीन कोवळी पाने पिवळी पडून शिरा हिरव्या राहिल्यास लोह किंवा झिंकची कमतरता.\n\n"
                "3. **उपाययोजना**: रोगासाठी बुरशीनाशक (मँकोझेब/कॉपर ऑक्सीक्लोराईड) फवारावे; अन्नद्रव्याच्या कमतरतेसाठी योग्य सूक्ष्म अन्नद्रव्ये किंवा खताचा डोस द्यावा.\n\n"
                "4. **CropSense AI शिफारस**: पानांचा फोटो काढून अचूक निदानासाठी **Disease Detection** साधन वापरा."
            )
        else:
            return (
                "### Plant Disease vs Nutrient Deficiency:\n\n"
                "1. **Direct Distinction**:\n"
                "   - **Plant Disease**: Biotic infectious pathology triggered by living pathogens (fungi, bacteria, viruses, phytoplasmas); spreads trans-canopy via spores, vectors, or splash.\n"
                "   - **Nutrient Deficiency**: Abiotic physiological disorder caused by sub-critical bioavailability of essential elements (N, P, K, Zn, Fe, B, Mg); non-infectious and soil-governed.\n\n"
                "2. **Diagnostic Differentiation Rules**:\n"
                "   - **Spatial Symmetry**: Deficiencies exhibit uniform, symmetrical field patterns matching soil contours. Diseases appear as isolated hot spots or focal concentric lesions.\n"
                "   - **Foliar Stratification**: Mobile nutrient deficiencies (N, P, K, Mg) emerge on older lower leaves first. Immobile deficiencies (Fe, Zn, Ca, B) manifest on young apical leaves. Pathogenic leaf spots occur randomly across canopies.\n"
                "   - **Physical Signs**: Fungal lesions display concentric rings (*Alternaria*), fuzzy sporulation, or bacterial exudate droplets.\n\n"
                "3. **Actionable Steps**: Inspect both leaf abaxial surfaces with a 10x loupe. If necrotic margins border halo zones, apply targeted fungicide (Mancozeb @ 2.5g/L). If interveinal chlorosis dominates across uniform terraces, apply chelated foliar micronutrients (Fe-EDTA or ZnSO4 @ 5g/L).\n\n"
                "4. **Advantages & Limitations**: Correct diagnosis averts misdirected pesticide expenditure. Limitation: Secondary fungal pathogens often colonize tissue weakened by chronic nutrient deficiency.\n\n"
                "5. **Precautions**: Never apply copper fungicides to plants exhibiting drought or acute nitrogen starvation.\n\n"
                "6. **CropSense AI Recommendation**: Submit a high-resolution leaf photograph to the **Disease Detection** tool for computer-vision classification."
            )

    # ──────────────────────────────────────────────────────────────────────────
    # 4. FERTILIZER SELECTION VS SOIL IMPROVEMENT
    # ──────────────────────────────────────────────────────────────────────────
    if cid == "FERTILIZER_VS_SOIL_IMPROVEMENT":
        if lang == "hi":
            return (
                "### उर्वरक चयन (Fertilizer Selection) बनाम भूमि सुधार (Soil Improvement):\n\n"
                "1. **सीधा अंतर**:\n"
                "   - **उर्वरक चयन**: चालू फसल को तत्काल पोषण देने के लिए सही रासायनिक/जैविक खाद (यूरिया, डीएपी, NPK 19:19:19) का चुनाव करना।\n"
                "   - **भूमि सुधार**: मिट्टी की भौतिक, रासायनिक और जैविक संरचना को लंबे समय के लिए सुधारना (जैसे क्षारीय मिट्टी में जिप्सम, अम्लीय मिट्टी में चूना, हरी खाद)।\n\n"
                "2. **कृषि वैज्ञानिक कारण**: उर्वरक पौधे को सीधे भोजन देते हैं; लेकिन यदि मिट्टी खराब, कठोर या खारी है, तो महंगे से महंगा उर्वरक भी पौधे नहीं ले पाएंगे। भूमि सुधार मिट्टी को उर्वरक सोखने योग्य बनाता है।\n\n"
                "3. **व्यावहारिक चरण**:\n"
                "   - भूमि सुधार के लिए: प्रति हेक्टेयर 8-10 टन गोबर खाद या वर्मीकम्पोस्ट डालें। क्षारीय मिट्टी में जिप्सम और जल निकासी करें।\n"
                "   - उर्वरक के लिए: मिट्टी परीक्षण रिपोर्ट के आधार पर बेसल डोज (बुवाई पर) और टॉप ड्रेसिंग (कल्ले निकलते समय) में NPK दें।\n\n"
                "4. **लाभ और सीमाएं**: भूमि सुधार से जल धारण क्षमता और जीवाणुओं की संख्या बढ़ती है। उर्वरक त्वरित वृद्धि देते हैं लेकिन अधिक रासायनिक प्रयोग से मिट्टी कठोर हो सकती है।\n\n"
                "5. **सावधानियां**: खारी या क्षारीय मिट्टी का सुधार किए बिना केवल यूरिया या डीएपी झोंकने से बचें।\n\n"
                "6. **CropSense AI टूल**: मिट्टी प्रकार जानने के लिए **Soil Classification** और सही खाद के लिए **Fertilizer Recommendation** टूल का प्रयोग करें।"
            )
        elif lang == "kn":
            return (
                "### ರಸಗೊಬ್ಬರ ಆಯ್ಕೆ ಮತ್ತು ಮಣ್ಣು ಸುಧಾರಣೆಯ ವ್ಯತ್ಯಾಸ:\n\n"
                "1. **ನೇರ ವ್ಯತ್ಯಾಸ**:\n"
                "   - **ರಸಗೊಬ್ಬರ ಆಯ್ಕೆ**: ಪ್ರಸ್ತುತ ಬೆಳೆಗೆ ತಕ್ಷಣದ ಪೋಷಕಾಂಶಗಳನ್ನು (NPK) ಒದಗಿಸಲು ಸೂಕ್ತ ಗೊಬ್ಬರವನ್ನು ಆಯ್ಕೆ ಮಾಡುವುದು.\n"
                "   - **ಮಣ್ಣು ಸುಧಾರಣೆ**: ಮಣ್ಣಿನ ಫಲವತ್ತತೆ, ಜೈವಿಕ ಇಂಗಾಲ ಮತ್ತು ಭೌತಿಕ ಗುಣಮಟ್ಟವನ್ನು ದೀರ್ಘಕಾಲಿಕವಾಗಿ ಹೆಚ್ಚಿಸುವುದು (ಉದಾ: ಜಿಪ್ಸಮ್, ಸುಣ್ಣ, ಹಸಿರೆಲೆ ಗೊಬ್ಬರ).\n\n"
                "2. **ವೈಜ್ಞಾನಿಕ ಅಂಶ**: ಮಣ್ಣು ಹಾಳಾಗಿದ್ದರೆ ನೀವು ಎಷ್ಟು ದುಬಾರಿ ಗೊಬ್ಬರ ಹಾಕಿದರೂ ಬೆಳೆ ಹೀರಿಕೊಳ್ಳುವುದಿಲ್ಲ. ಮಣ್ಣು ಸುಧಾರಣೆಯು ಗೊಬ್ಬರದ ಕ್ಷಮತೆಯನ್ನು ಹೆಚ್ಚಿಸುತ್ತದೆ.\n\n"
                "3. **ಕ್ರಮಗಳು**: ಮಣ್ಣು ಪರೀಕ್ಷೆ ನಡೆಸಿ; ಆಮ್ಲೀಯ ಮಣ್ಣಿಗೆ ಕೃಷಿ ಸುಣ್ಣ, ಕ್ಷಾರ ಮಣ್ಣಿಗೆ ಜಿಪ್ಸಮ್ ಮತ್ತು ಕೊಟ್ಟಿಗೆ ಗೊಬ್ಬರ ಬಳಸಿ.\n\n"
                "4. **CropSense AI ಸಲಹೆ**: ರಸಗೊಬ್ಬರ ಶಿಫಾರಸಿಗಾಗಿ **Fertilizer Recommendation** ಸಾಧನ ಬಳಸಿ."
            )
        elif lang == "mr":
            return (
                "### खत निवड (Fertilizer Selection) आणि जमीन सुधारणा (Soil Improvement) यातील फरक:\n\n"
                "1. **थेट फरक**:\n"
                "   - **खत निवड**: चालू पिकाला तात्काळ अन्नद्रव्ये देण्यासाठी योग्य खत (युरिया, डीएपी, १९:१९:१९) देणे.\n"
                "   - **जमीन सुधारणा**: जमिनीचा पोत, सेंद्रिय कर्ब, सामू (pH) आणि जलधारण क्षमता कायमस्वरूपी सुधारणे (उदा. जिप्सम, शेणखत, ताग-धैंचा).\n\n"
                "2. **वैज्ञानिक कारण**: खते झाडाला अन्न देतात, तर जमीन सुधारणा मातीचे आरोग्य सुधारते. जमीन खराब असेल तर रासायनिक खते वाया जातात.\n\n"
                "3. **उपाययोजना**: चोपण/क्षारपड जमिनीत जिप्सम टाकून पाणी निचरा करावा; दरवर्षी हेक्टरी ८-१० टन शेणखत घालावे.\n\n"
                "4. **CropSense AI शिफारस**: योग्य खताच्या सल्ल्यासाठी **Fertilizer Recommendation** साधन वापरा."
            )
        else:
            return (
                "### Fertilizer Selection vs Soil Improvement:\n\n"
                "1. **Direct Distinction**:\n"
                "   - **Fertilizer Selection**: Tactical prescription of synthetic or bio-fertilizers (Urea, DAP, 19:19:19, MOP) targeting the immediate nutrient uptake curve of the current crop.\n"
                "   - **Soil Improvement**: Strategic remediation of the physical, chemical, and biological soil matrix (amending sodicity with gypsum, acidity with lime, and aggregate porosity with organic matter).\n\n"
                "2. **Agronomic Principle**: Fertilizers feed the plant; amendments condition the soil. In compacted, sodic (pH >8.5), or low-carbon soils (<0.5% OC), applied fertilizers suffer severe volatilization, fixation, or leaching losses of 50–70%.\n\n"
                "3. **Actionable Steps**:\n"
                "   - **Soil Remediation**: Apply Gypsum (CaSO4) for alkali sodic reclamation; incorporate 8–10 t/ha Farmyard Manure (FYM) or green manure (*Sesbania*) prior to tillage.\n"
                "   - **Calibrated Fertilization**: Deliver NPK in split doses matching vegetative and reproductive demand peaks.\n\n"
                "4. **Advantages & Limitations**: Soil amendments restore biological microbial biomass; fertilizers maximize peak harvest yields but cannot fix saline or degraded soil structure.\n\n"
                "5. **Precautions**: Never broadcast high-analysis chemical fertilizers into dry, unamended sodic soils without establishing drainage.\n\n"
                "6. **CropSense AI Tool**: Consult **Soil Classification** to analyze soil parameters and the **Fertilizer Recommendation** tool for calibrated dosage."
            )

    # ──────────────────────────────────────────────────────────────────────────
    # 5. CROP RECOMMENDATION VS CROP ROTATION
    # ──────────────────────────────────────────────────────────────────────────
    if cid == "CROP_RECOMMENDATION_VS_ROTATION":
        if lang == "hi":
            return (
                "### फसल अनुशंसा (Crop Recommendation) बनाम फसल चक्र (Crop Rotation):\n\n"
                "1. **सीधा अंतर**:\n"
                "   - **फसल अनुशंसा**: आपके खेत की मिट्टी (NPK), वर्तमान मौसम और जलवायु के आधार पर एक सर्वोत्तम फसल का चयन करना।\n"
                "   - **फसल चक्र**: लगातार कई मौसमों में फसलों को अदल-बदल कर बोने की वैज्ञानिक योजना (जैसे: अनाज के बाद दलहन) ताकि मिट्टी की ताकत बनी रहे।\n\n"
                "2. **कृषि वैज्ञानिक कारण**: केवल एक मौसम की अच्छी फसल चुनना वर्तमान लाभ देता है; लेकिन लगातार एक ही फसल बोने से मिट्टी की एक ही गहराई के पोषक तत्व खत्म हो जाते हैं और कीड़े-बीमारियां घर बना लेते हैं। फसल चक्र कीट चक्र को तोड़ता है।\n\n"
                "3. **व्यावहारिक चक्र के उदाहरण**:\n"
                "   - खरीफ: धान या मक्का -> रबी: गेहूं या चना -> जायद: मूंग (ग्रीन ग्राम)।\n"
                "   - कपास के बाद गेहूं या चना लगाना।\n\n"
                "4. **लाभ और सीमाएं**: फसल चक्र से प्रति एकड़ 20-30% रासायनिक खाद की बचत होती है और दलहन की जड़ों से प्राकृतिक नाइट्रोजन जुड़ती है।\n\n"
                "5. **सावधानियां**: एक ही कुल (Family) की फसलें बार-बार न लगाएं (जैसे आलू के बाद टमाटर लगाने से झुलसा रोग बढ़ता है)।\n\n"
                "6. **CropSense AI टूल**: अपने जिले और मौसम के अनुसार सटीक फसल सुझाव के लिए **Crop Recommendation** टूल पर जाएँ।"
            )
        elif lang == "kn":
            return (
                "### ಬೆಳೆ ಶಿಫಾರಸು (Crop Recommendation) ಮತ್ತು ಬೆಳೆ ಪರಿವರ್ತನೆ (Crop Rotation) ವ್ಯತ್ಯಾಸ:\n\n"
                "1. **ನೇರ ವ್ಯತ್ಯಾಸ**:\n"
                "   - **ಬೆಳೆ ಶಿಫಾರಸು**: ನಿಮ್ಮ ಮಣ್ಣು ಮತ್ತು ಹವಾಮಾನಕ್ಕೆ ತಕ್ಕಂತೆ ಒಂದು ಸೂಕ್ತ ಬೆಳೆಯನ್ನು ಆಯ್ಕೆ ಮಾಡುವುದು.\n"
                "   - **ಬೆಳೆ ಪರಿವರ್ತನೆ**: ಮಣ್ಣಿನ ಫಲವತ್ತತೆ ಕಾಪಾಡಲು ಪ್ರತಿ ಋತುವಿನಲ್ಲಿ ಬೆಳೆಗಳನ್ನು ಬದಲಾಯಿಸಿ ಬೆಳೆಯುವ ಪದ್ಧತಿ (ಏಕದಳ ಧಾನ್ಯದ ನಂತರ ದ್ವಿದಳ ಧಾನ್ಯ).\n\n"
                "2. **ವೈಜ್ಞಾನಿಕ ಅಂಶ**: ಒಂದೇ ಬೆಳೆಯನ್ನು ಸತತವಾಗಿ ಬೆಳೆದರೆ ಕೀಟ-ರೋಗಗಳು ಹೆಚ್ಚುತ್ತವೆ ಮತ್ತು ಮಣ್ಣು ಬರಡಾಗುತ್ತದೆ. ಬೆಳೆ ಪರಿವರ್ತನೆಯು ನೈಸರ್ಗಿಕ ಸಾರಜನಕವನ್ನು ಹೆಚ್ಚಿಸುತ್ತದೆ.\n\n"
                "3. **ಉತ್ತಮ ಕ್ರಮ**: ಭತ್ತ – ಗೋಧಿ – ಹೆಸರುಕಾಳು ಅಥವಾ ಜೋಳದ ನಂತರ ಕಡಲೆ ಬೆಳೆಯುವುದು.\n\n"
                "4. **CropSense AI ಸಲಹೆ**: ನಿಮ್ಮ ಜಮೀನಿಗೆ ಸೂಕ್ತ ಬೆಳೆ ತಿಳಿಯಲು **Crop Recommendation** ಸಾಧನ ಬಳಸಿ."
            )
        elif lang == "mr":
            return (
                "### पीक शिफारस (Crop Recommendation) आणि पीक फेरपालट (Crop Rotation) यातील फरक:\n\n"
                "1. **थेट फरक**:\n"
                "   - **पीक शिफारस**: आपल्या जमिनीचा प्रकार, NPK आणि हवामानानुसार एका विशिष्ट हंगामासाठी योग्य पीक निवडणे.\n"
                "   - **पीक फेरपालट**: जमिनीची सुपीकता टिकवण्यासाठी आणि किडींचा प्रादुर्भाव रोखण्यासाठी हंगामागणिक वेगवेगळ्या पिकांची लागवड करणे.\n\n"
                "2. **वैज्ञानिक कारण**: एकाच पिकाची वारंवार लागवड केल्यास जमिनीतील ठराविक अन्नद्रव्ये संपतात. फेरपालटीमुळे कडधान्यांच्या मुळांमधील गाठी हवेतील नत्र जमिनीत साठवतात.\n\n"
                "3. **उत्कृष्ट पीक फेरपालट**: सोयाबीन नंतर हरभरा, किंवा कापूस नंतर गहू.\n\n"
                "4. **CropSense AI शिफारस**: अचूक पीक निवडीसाठी **Crop Recommendation** साधन वापरा."
            )
        else:
            return (
                "### Crop Recommendation vs Crop Rotation:\n\n"
                "1. **Direct Distinction**:\n"
                "   - **Crop Recommendation**: Single-season matching engine aligning parcel soil chemistry (NPK, pH), seasonal moisture, and agro-climatic boundaries to a high-yielding crop.\n"
                "   - **Crop Rotation**: Multi-year temporal succession of disparate crop botanies (Cereal -> Legume -> Oilseed) engineered to sustain soil health and disrupt pest cycles.\n\n"
                "2. **Agronomic Principle**: Monoculture mining depletes uniform soil strata and allows host-specific soil fungi (*Fusarium*, *Macrophomina*) to proliferate. Rotations alternating deep taproot with shallow fibrous systems balance nutrient extraction.\n\n"
                "3. **Recommended Rotational Sequences**:\n"
                "   - **Intensive Cereal**: Rice – Wheat – Summer Moong (adds 35 kg biological N/ha).\n"
                "   - **Rainfed Vertisols**: Cotton – Chickpea/Sorghum.\n\n"
                "4. **Advantages & Limitations**: Rotation suppresses intractable weed banks (*Phalaris minor*) and improves aggregate water infiltration. Limitation: Demands multi-crop farm implements and market adaptability.\n\n"
                "5. **Precautions**: Do not rotate solanaceous hosts consecutively (e.g. Potato followed by Tomato) to prevent bacterial wilt escalation.\n\n"
                "6. **CropSense AI Recommendation**: Explore the **Crop Recommendation** tool to run machine-learning suitability checks for your district."
            )

    # ──────────────────────────────────────────────────────────────────────────
    # 6. IRRIGATION SCHEDULING VS WATER CONSERVATION
    # ──────────────────────────────────────────────────────────────────────────
    if cid in ("IRRIGATION_SCHEDULING_VS_CONSERVATION", "DRAINAGE_WATERLOGGING"):
        if cid == "DRAINAGE_WATERLOGGING":
            if lang == "hi":
                return (
                    "### खेत में जलभराव (Waterlogging) और जल निकासी (Drainage) प्रबंधन:\n\n"
                    "1. **सीधा उत्तर**: खेत में पानी भरने से जड़ों को ऑक्सीजन नहीं मिलती (Root Hypoxia), जिससे पौधे पीले पड़कर सूखने लगते हैं। तत्काल जल निकासी अनिवार्य है।\n\n"
                    "2. **कृषि वैज्ञानिक कारण**: 24 घंटे से अधिक पानी खड़ा रहने पर जड़ों की सांस रुक जाती है, पोषक तत्व लेने की क्षमता खत्म हो जाती है और फाइटोफ्थोरा/जड़ सड़न फफूंद का हमला होता है।\n\n"
                    "3. **व्यावहारिक चरण**:\n"
                    "   - खेत के ढलान की ओर 30 सेमी गहरी जल निकासी नालियां (Drainage Ditches) खोदकर अतिरिक्त पानी बाहर निकालें।\n"
                    "   - पानी निकलने के बाद मिट्टी में हवा आने दें; तुरंत भारी जुताई न करें।\n"
                    "   - जलभराव के तनाव से उबारने के लिए 1% यूरिया या 19:19:19 का पर्णीय स्प्रे करें।\n\n"
                    "4. **लाभ और सीमाएं**: उचित जल निकासी से फसल को सड़ने से बचाया जा सकता है।\n\n"
                    "5. **सावधानियां**: जलभराव वाली गीली मिट्टी में भारी ट्रैक्टर चलाने से मिट्टी हमेशा के लिए कड़ी हो जाती है।\n\n"
                    "6. **CropSense AI टूल**: आगामी वर्षा पूर्वानुमान के लिए **Weather** पेज देखें और सिंचाई योजना के लिए **Smart Irrigation** टूल का प्रयोग करें।"
                )
            elif lang == "kn":
                return (
                    "### ಜಮೀನಿನಲ್ಲಿ ನೀರು ನಿಲ್ಲುವುದು (Waterlogging) ಮತ್ತು ನೀರು ಬಸಿಯುವಿಕೆ (Drainage):\n\n"
                    "1. **ನೇರ ಉತ್ತರ**: ಗದ್ದೆಯಲ್ಲಿ ಹೆಚ್ಚು ನೀರು ನಿಂತರೆ ಬೇರುಗಳಿಗೆ ಗಾಳಿ ಸಿಗದೆ ಸಸಿಗಳು ಹಳದಿಯಾಗಿ ಸಾಯುತ್ತವೆ. ತಕ್ಷಣ ಕಾಲುವೆ ಮಾಡಿ ನೀರನ್ನು ಹೊರಹಾಕಿ.\n\n"
                    "2. **ವೈಜ್ಞಾನಿಕ ಅಂಶ**: 24 ಗಂಟೆಗಳಿಗಿಂತ ಹೆಚ್ಚು ನೀರು ನಿಂತರೆ ಬೇರು ಕೊಳೆತ ರೋಗ ಬರುತ್ತದೆ. ನೀರು ಬಸಿದು ಹೋದ ನಂತರ 1% ಯೂರಿಯಾ ಸಿಂಪಡಿಸಿ.\n\n"
                    "3. **CropSense AI ಸಲಹೆ**: ಲೈವ್ ಮಳೆ ಮುನ್ಸೂಚನೆಗಾಗಿ **Weather** ಪುಟ ನೋಡಿ."
                )
            elif lang == "mr":
                return (
                    "### शेतात पाणी साचणे (Waterlogging) आणि निचरा (Drainage) व्यवस्थापन:\n\n"
                    "1. **थेट उत्तर**: शेतात सतत पाणी साचल्यास मुळांना ऑक्सिजन मिळत नाही आणि पीक पिवळे पडून मरते. तातडीने पाण्याचा निचरा करा.\n\n"
                    "2. **वैज्ञानिक कारण**: मुळांना प्राणवायू न मिळाल्याने मूळकूज रोगाचा प्रादुर्भाव होतो. पाणी निघून गेल्यावर १९:१९:१९ ची हलकी फवारणी पिकाला ताजेतवाने करते.\n\n"
                    "3. **काळजी**: दलदलीच्या जमिनीत अवजारे चालवू नका.\n\n"
                    "4. **CropSense AI शिफारस**: पावसाच्या अंदाजासाठी **Weather** पेज पहा."
                )
            else:
                return (
                    "### Waterlogging Mitigation & Field Drainage Management:\n\n"
                    "1. **Direct Answer**: Standing water suffocates root respiration (root hypoxia), inducing acute nutrient shutdown and foliar yellowing within 24–48 hours. Expedite drainage trenches immediately.\n\n"
                    "2. **Agronomic Principle**: Saturated root-zones deplete soil dissolved oxygen, provoking anaerobic toxins and virulent oomycete root rots (*Phytophthora*, *Pythium*).\n\n"
                    "3. **Actionable Steps**:\n"
                    "   - Excavate surface relief drainage trenches (30 cm deep) along natural slope contours.\n"
                    "   - Post-drainage, spray 1% Urea or water-soluble 19:19:19 (5g/L) to deliver foliar nutrition while roots recover.\n\n"
                    "4. **Precautions**: Do not traffic heavy machinery across waterlogged clay Vertisols to prevent permanent subsoil hardpan compaction.\n\n"
                    "5. **CropSense AI Tool**: Verify rainfall forecasts on the **Weather** page before taking irrigation decisions."
                )

        # Standard Irrigation Scheduling vs Conservation
        if lang == "hi":
            return (
                "### सिंचाई निर्धारण (Scheduling) बनाम जल संरक्षण (Water Conservation):\n\n"
                "1. **सीधा अंतर**:\n"
                "   - **सिंचाई निर्धारण**: यह तय करना कि फसल को *कब* और *कितना* पानी देना है (फसल की अवस्था और मिट्टी की नमी के आधार पर)।\n"
                "   - **जल संरक्षण**: खेत में पानी के नुकसान को रोकने और पानी बचाने की तकनीकें अपनाना (जैसे ड्रिप सिंचाई, स्प्रिंकलर, मल्चिंग)।\n\n"
                "2. **कृषि वैज्ञानिक कारण**: निर्धारण से पौधे को जल तनाव (Moisture Stress) से बचाया जाता है; जबकि संरक्षण विधियां वाष्पीकरण और पानी के रिसाव को 40-50% तक कम करती हैं।\n\n"
                "3. **व्यावहारिक चरण**:\n"
                "   - निर्धारण: मिट्टी की 15 सेमी गहराई से मिट्टी लेकर लड्डू बनाएं। यदि बंधे तो सिंचाई न करें; गेहूं में ताज जड़ (CRI) और फूल आते समय पानी अवश्य दें।\n"
                "   - संरक्षण: ड्रिप प्रणाली लगाएं और फसल अवशेषों की 5-7 सेमी मोटी मल्चिंग बिछाएं।\n\n"
                "4. **लाभ और सीमाएं**: ड्रिप से खरपतवार कम उगते हैं और खाद भी पानी के साथ (फर्टिगेशन) दी जा सकती है।\n\n"
                "5. **सावधानियां**: अगले 24-48 घंटों में बारिश का अनुमान होने पर कभी सिंचाई न करें।\n\n"
                "6. **CropSense AI टूल**: लाइव मौसम आधारित सिंचाई सलाह के लिए **Smart Irrigation** टूल का उपयोग करें।"
            )
        elif lang == "kn":
            return (
                "### ನೀರಾವರಿ ವೇಳಾಪಟ್ಟಿ (Scheduling) ಮತ್ತು ನೀರಿನ ಸಂರಕ್ಷಣೆ (Conservation) ವ್ಯತ್ಯಾಸ:\n\n"
                "1. **ನೇರ ವ್ಯತ್ಯಾಸ**:\n"
                "   - **ನೀರಾವರಿ ವೇಳಾಪಟ್ಟಿ**: ಬೆಳೆಗೆ *ಯಾವಾಗ* ಮತ್ತು *ಎಷ್ಟು* ನೀರು ಕೊಡಬೇಕೆಂದು ನಿರ್ಧರಿಸುವುದು.\n"
                "   - **ನೀರಿನ ಸಂರಕ್ಷಣೆ**: ನೀರು ವ್ಯರ್ಥವಾಗದಂತೆ ಹನಿ ನೀರಾವರಿ, ತುಂತುರು ನೀರಾವರಿ ಮತ್ತು ಮಲ್ಚಿಂಗ್ ವಿಧಾನಗಳನ್ನು ಬಳಸುವುದು.\n\n"
                "2. **ವೈಜ್ಞಾನಿಕ ಅಂಶ**: ಸರಿಯಾದ ವೇಳಾಪಟ್ಟಿಯು ಬೆಳೆಗೆ ನೀರಿನ ಕೊರತೆಯಾಗದಂತೆ ನೋಡಿಕೊಳ್ಳುತ್ತದೆ; ಹನಿ ನೀರಾವರಿಯು 40-50% ನೀರನ್ನು ಉಳಿಸುತ್ತದೆ.\n\n"
                "3. **CropSense AI ಸಲಹೆ**: ಲೈವ್ ಹವಾಮಾನ ಆಧಾರಿತ ನೀರಾವರಿ ಲೆಕ್ಕಾಚಾರಕ್ಕಾಗಿ **Smart Irrigation** ಸಾಧನ ಬಳಸಿ."
            )
        elif lang == "mr":
            return (
                "### सिंचन वेळापत्रक (Scheduling) आणि पाणी बचत (Water Conservation) यातील फरक:\n\n"
                "1. **थेट फरक**:\n"
                "   - **सिंचन वेळापत्रक**: पिकाला *केव्हा* आणि *किती* पाणी द्यायचे याचे नियोजन करणे.\n"
                "   - **पाणी बचत**: ठिबक, तुषार सिंचन किंवा आच्छादन (Mulching) तंत्रज्ञानाचा वापर करून पाण्याचा अपव्यय टाळणे.\n\n"
                "2. **वैज्ञानिक कारण**: पिकाच्या संवेदनशील अवस्थेत (उदा. फुलोरा, दाणे भरणे) पाणी दिल्यास उत्पादन वाढते; ठिबक सिंचनाने पाण्याची ५०% बचत होते.\n\n"
                "3. **CropSense AI शिफारस**: हवामानानुसार पाणी देण्याचा सल्ला घेण्यासाठी **Smart Irrigation** साधन वापरा."
            )
        else:
            return (
                "### Irrigation Scheduling vs Water Conservation:\n\n"
                "1. **Direct Distinction**:\n"
                "   - **Irrigation Scheduling**: Temporal optimization determining *when* and *how much* water to apply based on root-zone depletion and critical phenological growth stages.\n"
                "   - **Water Conservation**: Physical systems and agronomic methods (drip, micro-sprinklers, laser leveling, mulching) designed to suppress evaporative and deep percolation losses.\n\n"
                "2. **Agronomic Principle**: Scheduling preserves soil matric potential within plant-available thresholds, preventing drought stress. Conservation multiplies Water-Use Efficiency (WUE), conserving 40–60% volume.\n\n"
                "3. **Actionable Steps**:\n"
                "   - **Scheduling Check**: Probe soil at 15 cm depth; postpone irrigation if rainfall (>5 mm) is forecasted within 48 hours.\n"
                "   - **Conservation Deployment**: Lay 25-micron reflective poly-mulch or 5 t/ha organic straw mulch to cut surface evaporation by 50%.\n\n"
                "4. **Advantages & Limitations**: Drip fertigation allows simultaneous micro-nutrient delivery directly to root hairs. Limitation: High initial capital outlay for drip infrastructure.\n\n"
                "5. **Precautions**: Avoid diurnal flood irrigation during midday heat to prevent thermal plant shock and foliar humidity outbreaks.\n\n"
                "6. **CropSense AI Tool**: Access the **Smart Irrigation** module for automated growth-stage recommendations."
            )

    # ──────────────────────────────────────────────────────────────────────────
    # 7. PEST IDENTIFICATION VS PEST PREVENTION
    # ──────────────────────────────────────────────────────────────────────────
    if cid == "PEST_IDENTIFICATION_VS_PREVENTION":
        if lang == "hi":
            return (
                "### कीट पहचान (Pest Identification) बनाम कीट रोकथाम (Pest Prevention):\n\n"
                "1. **सीधा अंतर**:\n"
                "   - **कीट पहचान**: पौधे पर लगे कीड़े के प्रकार (जैसे रस चूसक, तना छेदक, इल्ली) और उसके नुकसान के लक्षणों को ठीक-ठीक पहचानना।\n"
                "   - **कीट रोकथाम**: खेत में कीटों का प्रकोप होने से पहले ही बचाव के अग्रिम उपाय करना (जैसे फेरोमोन ट्रैप, नीम का तेल, मित्र कीटों की रक्षा)।\n\n"
                "2. **कृषि वैज्ञानिक कारण**: बिना पहचान के अंधाधुंध कीटनाशक छिड़कने से मित्र कीट (मधुमक्खी, लेडीबर्ड बीटल) मर जाते हैं और हानिकारक कीटों में प्रतिरोधक क्षमता (Resistance) आ जाती है। रोकथाम से 70% कीट प्रकोप पहले ही रुक जाता है।\n\n"
                "3. **व्यावहारिक चरण**:\n"
                "   - **रोकथाम**: प्रति एकड़ 5-6 फेरोमोन ट्रैप और 15-20 पीले चिपचिपे कार्ड लगाएं। प्रारंभिक अवस्था में नीम का तेल (1500 ppm, 5 मिली/लीटर) छिड़कें।\n"
                "   - **पहचान**: पत्तियों के नीचे सफेद मक्खी या एफिड्स देखें। तने में छेद और बुरादा दिखे तो यह तना छेदक है।\n\n"
                "4. **लाभ और सीमाएं**: जैविक रोकथाम पर्यावरण सुरक्षित रखती है। रासायनिक छिड़काव केवल तभी करें जब कीट आर्थिक क्षति स्तर (ETL) पार कर जाए।\n\n"
                "5. **सावधानियां**: फूल आते समय तेज कीटनाशक न छिड़कें ताकि परागण करने वाली मधुमक्खियां सुरक्षित रहें। मास्क व दस्ताने पहनें।\n\n"
                "6. **CropSense AI टूल**: प्रभावित पौधे की फोटो खींचकर सटीक पहचान के लिए **Disease Detection** टूल का प्रयोग करें।"
            )
        elif lang == "kn":
            return (
                "### ಕೀಟ ಗುರುತಿಸುವಿಕೆ (Identification) ಮತ್ತು ಕೀಟ ತಡೆಗಟ್ಟುವಿಕೆ (Prevention) ವ್ಯತ್ಯಾಸ:\n\n"
                "1. **ನೇರ ವ್ಯತ್ಯಾಸ**:\n"
                "   - **ಕೀಟ ಗುರುತಿಸುವಿಕೆ**: ಬೆಳೆಗೆ ಹಾನಿ ಮಾಡುತ್ತಿರುವ ಕೀಟ ಯಾವುದೆಂದು (ರಸಹೀರುವ ಕೀಟ, ಕಾಂಡ ಕೊರೆಯುವ ಹುಳು) ನಿಖರವಾಗಿ ಪತ್ತೆಹಚ್ಚುವುದು.\n"
                "   - **ಕೀಟ ತಡೆಗಟ್ಟುವಿಕೆ**: ಕೀಟಗಳು ಬಾರದಂತೆ ಮುಂಚಿತವಾಗಿಯೇ ಮುನ್ನೆಚ್ಚರಿಕೆ ಕ್ರಮಗಳನ್ನು (ಹಳದಿ ಬಲೆಗಳು, ಬೇವಿನ ಎಣ್ಣೆ ಸಿಂಪಡಣೆ) ಕೈಗೊಳ್ಳುವುದು.\n\n"
                "2. **ವೈಜ್ಞಾನಿಕ ಅಂಶ**: ಸರಿಯಾದ ಕೀಟ ತಿಳಿಯದೆ ಔಷಧಿ ಸಿಂಪಡಿಸಿದರೆ ಉಪಕಾರಿ ಕೀಟಗಳು ನಾಶವಾಗುತ್ತವೆ. ಮುನ್ನೆಚ್ಚರಿಕೆಯು ರಾಸಾಯನಿಕಗಳ ಖರ್ಚನ್ನು ಉಳಿಸುತ್ತದೆ.\n\n"
                "3. **ಕ್ರಮಗಳು**: ಎಕರೆಗೆ ಹಳದಿ ಜಿಗುಟು ಬಲೆಗಳನ್ನು ಅಳವಡಿಸಿ ಮತ್ತು ಬೇವಿನ ಕಷಾಯ ಬಳಸಿ.\n\n"
                "4. **CropSense AI ಸಲಹೆ**: ಕೀಟ ಮತ್ತು ರೋಗ ಪತ್ತೆಗಾಗಿ **Disease Detection** ಸಾಧನ ಬಳಸಿ."
            )
        elif lang == "mr":
            return (
                "### कीड ओळख (Pest Identification) आणि कीड प्रतिबंध (Pest Prevention) यातील फरक:\n\n"
                "1. **थेट फरक**:\n"
                "   - **कीड ओळख**: पिकावरील कीड कोणती आहे (मावा, तुडतुडे, खोडकीड, अळी) हे तपासून निश्चित करणे.\n"
                "   - **कीड प्रतिबंध**: कीड येण्यापूर्वीच प्रतिबंधात्मक उपाय (कामगंध सापळे, पिवळे चिकट सापळे, निंबोळी अर्क) करणे.\n\n"
                "2. **वैज्ञानिक कारण**: चुकीच्या कीटकनाशकांच्या फवारणीमुळे मित्रकिडी मरतात आणि किडींची प्रतिकारशक्ती वाढते. प्रतिबंधात्मक उपायांनी सुरुवातीलाच प्रादुर्भाव रोखता येतो.\n\n"
                "3. **उपाययोजना**: हेक्टरी १५-२० पिवळे सापळे लावावेत. पिकांवर निंबोळी तेलाची (५ मिली/लिटर) प्रतिबंधात्मक फवारणी करावी.\n\n"
                "4. **CropSense AI शिफारस**: किडीच्या अचूक निदानासाठी **Disease Detection** साधन वापरा."
            )
        else:
            return (
                "### Pest Identification vs Pest Prevention:\n\n"
                "1. **Direct Distinction**:\n"
                "   - **Pest Identification**: Precise morphological and symptomological diagnosis of insect species (sucking vs chewing, stem borers vs foliar defoliators) and feeding damage.\n"
                "   - **Pest Prevention**: Proactive Integrated Pest Management (IPM) protocols (pheromone traps, yellow sticky traps, neem repellents, trap crops) suppressing populations below Economic Threshold Levels (ETL).\n\n"
                "2. **Agronomic Principle**: Blind pesticide broad-spectrum spraying eradicates natural predators (ladybugs, lacewings, parasitoids) and induces insecticide resistance. Prophylactic IPM prevents up to 70% of outbreaks naturally.\n\n"
                "3. **Actionable Steps**:\n"
                "   - **Prevention**: Install 15–20 Yellow Sticky Traps/acre for sucking pests; mount 4–5 Pheromone Traps for Lepidopteran borers; apply preventive cold-pressed Neem Oil (1500 ppm @ 5 ml/L).\n"
                "   - **Identification**: Inspect leaf abaxial margins for honeydew/sooty mold (whiteflies/aphids) or stem entry pinholes with frass (stem borer).\n\n"
                "4. **Advantages & Limitations**: Cultural prevention preserves pollinators and ecology. Limitation: Synthetic rescue chemistry becomes mandatory if pest pressure crosses Economic Injury Level (EIL).\n\n"
                "5. **Precautions**: Never spray neurotoxic insecticides during active flowering hours to safeguard pollinating honeybees.\n\n"
                "6. **CropSense AI Tool**: Upload photographs of foliar insect damage to the **Disease Detection** tool for instant identification."
            )

    # ──────────────────────────────────────────────────────────────────────────
    # 8. HARVEST MATURITY VS YIELD PREDICTION
    # ──────────────────────────────────────────────────────────────────────────
    if cid == "HARVEST_MATURITY_VS_YIELD_PREDICTION":
        if lang == "hi":
            return (
                "### कटाई परिपक्वता (Harvest Maturity) बनाम उपज पूर्वानुमान (Yield Prediction):\n\n"
                "1. **सीधा अंतर**:\n"
                "   - **कटाई परिपक्वता**: पौधे के उस शारीरिक संकेत (Maturity Sign) की पहचान करना जब दाना पूरी तरह पक चुका है और कटाई के लिए तैयार है।\n"
                "   - **उपज पूर्वानुमान**: पूरे खेत से कुल कितने क्विंटल या टन प्रति हेक्टेयर पैदावार मिलेगी, इसका गणितीय या मॉडल आधारित अनुमान लगाना।\n\n"
                "2. **कृषि वैज्ञानिक कारण**: कच्ची फसल काटने पर दाने सिकुड़ जाते हैं और वजन कम हो जाता है। बहुत देर से काटने पर बालियां खेत में बिखरने (Shattering) लगती हैं और चिड़ियों द्वारा नुकसान होता है। सही समय पर कटाई से अधिकतम गुणवत्ता मिलती है।\n\n"
                "3. **परिपक्वता की पहचान के व्यावहारिक लक्षण**:\n"
                "   - **गेहूं और धान**: 80-85% बालियां सुनहरी पीली पड़ जाएं और दाने को नाखून से दबाने पर दूध न निकले बल्कि दाना कड़ा हो (नमी <20%)।\n"
                "   - **मक्का**: दाने के आधार पर काली परत (Black Layer) बन जाना।\n\n"
                "4. **उपज पूर्वानुमान के कारक**: मौसम, बुवाई का समय, संतुलित खाद और बालियों की संख्या पर कुल पैदावार निर्भर करती है।\n\n"
                "5. **सावधानियां**: कटाई के बाद दानों को धूप में सुखाकर नमी 10-12% तक लाएं, तभी सुरक्षित भंडारण करें।\n\n"
                "6. **CropSense AI टूल**: अपने राज्य, जिले और फसल के आधार पर ऐतिहासिक मॉडल से उपज अनुमान के लिए **Yield Prediction** टूल पर जाएँ।"
            )
        elif lang == "kn":
            return (
                "### ಕೊಯ್ಲಿನ ಪಕ್ವತೆ (Harvest Maturity) ಮತ್ತು ಇಳುವರಿ ಮುನ್ಸೂಚನೆ (Yield Prediction) ವ್ಯತ್ಯಾಸ:\n\n"
                "1. **ನೇರ ವ್ಯತ್ಯಾಸ**:\n"
                "   - **ಕೊಯ್ಲಿನ ಪಕ್ವತೆ**: ಬೆಳೆಯು ಕೊಯ್ಲಿಗೆ ಸಿದ್ಧವಾಗಿದೆ ಎಂದು ತೋರಿಸುವ ಭೌತಿಕ ಲಕ್ಷಣಗಳನ್ನು ಗುರುತಿಸುವುದು.\n"
                "   - **ಇಳುವರಿ ಮುನ್ಸೂಚನೆ**: ಒಟ್ಟಾರೆ ಎಷ್ಟು ಟನ್ ಅಥವಾ ಕ್ವಿಂಟಾಲ್ ಇಳುವರಿ ಬರಬಹುದು ಎಂದು ಅಂದಾಜಿಸುವುದು.\n\n"
                "2. **ವೈಜ್ಞಾನಿಕ ಅಂಶ**: ಬೆಳೆ ಹಸಿಯಾಗಿರುವಾಗ ಕೊಯ್ಲು ಮಾಡಿದರೆ ಕಾಳುಗಳು ಒಣಗಿ ತೂಕ ಕಡಿಮೆಯಾಗುತ್ತದೆ; ತಡವಾಗಿ ಕೊಯ್ಲು ಮಾಡಿದರೆ ಕಾಳುಗಳು ಉದುರಿ ನಷ್ಟವಾಗುತ್ತದೆ.\n\n"
                "3. **ಪಕ್ವತೆಯ ಲಕ್ಷಣಗಳು**: 80-85% ತೆನೆಗಳು ಚಿನ್ನದ ಹಳದಿ ಬಣ್ಣಕ್ಕೆ ತಿರುಗಿರಬೇಕು ಮತ್ತು ಕಾಳು ಗಟ್ಟಿಯಾಗಿರಬೇಕು (ತೇವಾಂಶ 20% ಗಿಂತ ಕಡಿಮೆ).\n\n"
                "4. **CropSense AI ಸಲಹೆ**: ನಿಮ್ಮ ಜಿಲ್ಲೆ ಮತ್ತು ಬೆಳೆಗೆ ನಿಖರ ಇಳುವರಿ ಅಂದಾಜು ಪಡೆಯಲು **Yield Prediction** ಸಾಧನ ಬಳಸಿ."
            )
        elif lang == "mr":
            return (
                "### कापणीची पक्वता (Harvest Maturity) आणि उत्पादन अंदाज (Yield Prediction) यातील फरक:\n\n"
                "1. **थेट फरक**:\n"
                "   - **कापणीची पक्वता**: पीक पूर्णपणे भरले असून कापणीसाठी तयार आहे हे दर्शवणारी लक्षणे.\n"
                "   - **उत्पादन अंदाज**: संपूर्ण शेतातून अंदाजे किती क्विंटल किंवा टन उत्पादन मिळेल याची आकडेमोड.\n\n"
                "2. **वैज्ञानिक कारण**: वेळेपूर्वी कापणी केल्यास दाणे बारीक राहतात, आणि उशिरा कापणी केल्यास दाणे शेतात झडतात. योग्य पक्वतेवर कापणी केल्यास सर्वोत्तम बाजारभाव मिळतो.\n\n"
                "3. **लक्षणे**: पिकाची पाने आणि लोंब्या ८५% पिवळ्या-सोनेरी होतात आणि दाणा नखाने दाबल्यास तुटत नाही.\n\n"
                "4. **CropSense AI शिफारस**: पिकाच्या उत्पादन अंदाजासाठी **Yield Prediction** साधन वापरा."
            )
        else:
            return (
                "### Harvest Maturity vs Yield Prediction:\n\n"
                "1. **Direct Distinction**:\n"
                "   - **Harvest Maturity**: Determination of the exact physiological termination point where dry matter accumulation ceases and moisture drops to harvestable thresholds.\n"
                "   - **Yield Prediction**: Statistical or empirical modeling estimating realized field harvest volume (tonnes/ha or quintals/acre) prior to cutting.\n\n"
                "2. **Agronomic Principle**: Harvesting prematurely results in shriveled grains with low test weight and high milling breakage. Delayed harvesting triggers panicle shattering, lodging, and pre-harvest sprouting.\n\n"
                "3. **Diagnostic Maturity Indices**:\n"
                "   - **Cereals (Paddy/Wheat)**: 85% of panicles transition to golden straw color; grain moisture reaches <20%; fingernail dent test yields a firm snap rather than milky fluid.\n"
                "   - **Maize**: Emergence of the placental 'Black Layer' at kernel hilum base.\n\n"
                "4. **Advantages & Limitations**: Visual maturity indicators guarantee maximum seed viability and milling recovery. Yield predictions facilitate logistical planning (storage, transport, labor).\n\n"
                "5. **Precautions**: Sun-dry harvested grains to safe moisture (<12% for cereals, <8% for oilseeds) prior to bag storage to prevent mould aflatoxins.\n\n"
                "6. **CropSense AI Tool**: Access the **Yield Prediction** module to calculate empirical yield forecasts for your state and district."
            )

    # ──────────────────────────────────────────────────────────────────────────
    # 9. SOWING METHODS, SPACING, DEPTH & NURSERY MANAGEMENT
    # ──────────────────────────────────────────────────────────────────────────
    if cid == "SOWING_SPACING_NURSERY":
        if lang == "hi":
            return (
                "### वैज्ञानिक बुवाई विधियां, दूरी, गहराई और नर्सरी प्रबंधन:\n\n"
                "1. **सीधा उत्तर**: सही गहराई (2-5 सेमी), उचित कतार से कतार दूरी और स्वस्थ नर्सरी तैयार करने से अंकुरण और पैदावार में 20-30% का इजाफा होता है।\n\n"
                "2. **कृषि वैज्ञानिक कारण**: बीज को अधिक गहरा बोने पर अंकुर बाहर नहीं आ पाता और बीज मिट्टी में सड़ जाता है; उथला बोने पर नमी न मिलने या चिड़ियों द्वारा चुग लिए जाने का खतरा रहता है।\n\n"
                "3. **व्यावहारिक नियम**:\n"
                "   - **बुवाई की गहराई**: बीज के आकार का 2.5 से 3 गुना गहराई पर बोएं (गेहूं: 4-5 सेमी, सरसों/बाजरा: 2-3 सेमी)।\n"
                "   - **कतार से कतार दूरी**: गेहूं में 20-22.5 सेमी, चना/सोयाबीन में 30-45 सेमी, कपास में 90-120 सेमी।\n"
                "   - **नर्सरी प्रबंधन (धान/सब्जियां)**: जमीन से 15 सेमी ऊंची उठी हुई क्यारियां (Raised Beds) बनाएं। 20-25 दिन की स्वस्थ पौध ही खेत में रोपे।\n\n"
                "4. **लाभ और सीमाएं**: कतारबद्ध बुवाई (Line Sowing) से निराई-गुड़ाई, हवा और धूप का संचार बेहतर होता है।\n\n"
                "5. **सावधानियां**: रोपाई से 2-3 दिन पहले नर्सरी का पानी रोककर पौधों को 'हार्डन' (सख्त) करें ताकि खेत में रोपाई का झटका न लगे।\n\n"
                "6. **CropSense AI टूल**: अपनी फसल और मिट्टी के अनुकूल सुझाव के लिए **Crop Recommendation** टूल देखें।"
            )
        elif lang == "kn":
            return (
                "### ಬಿತ್ತನೆ ವಿಧಾನಗಳು, ಅಂತರ, ಆಳ ಮತ್ತು ಸಸಿಮಡಿ ನಿರ್ವಹಣೆ:\n\n"
                "1. **ನೇರ ಉತ್ತರ**: ಸರಿಯಾದ ಸಾಲಿನ ಅಂತರ ಮತ್ತು 2-4 ಸೆಂ.ಮೀ ಆಳದಲ್ಲಿ ಬಿತ್ತನೆ ಮಾಡುವುದರಿಂದ ಅತ್ಯುತ್ತಮ ಮೊಳಕೆ ಬರುತ್ತದೆ.\n\n"
                "2. **ವೈಜ್ಞಾನಿಕ ಅಂಶ**: ಹೆಚ್ಚು ಆಳದಲ್ಲಿ ಬಿತ್ತಿದರೆ ಸಸಿ ಹೊರಬರುವುದಿಲ್ಲ. ಸಾಲು ಬಿತ್ತನೆಯು ಕಳೆ ಕೀಳಲು ಮತ್ತು ಕೀಟ ನಿರ್ವಹಣೆಗೆ ಸುಲಭವಾಗಿಸುತ್ತದೆ.\n\n"
                "3. **ಸಸಿಮಡಿ ನಿರ್ವಹಣೆ**: ತರಕಾರಿಗಳಿಗೆ ಎತ್ತರಿಸಿದ ಸಸಿಮಡಿಗಳನ್ನು (Raised beds) ಬಳಸಿ. 20-25 ದಿನಗಳ ಸಸಿಗಳನ್ನು ನಾಟಿ ಮಾಡಿ.\n\n"
                "4. **CropSense AI ಸಲಹೆ**: ವಿವರಗಳಿಗೆ **Crop Recommendation** ಸಾಧನ ಬಳಸಿ."
            )
        elif lang == "mr":
            return (
                "### पेरणी पद्धती, अंतर, खोली आणि रोपवाटिका व्यवस्थापन:\n\n"
                "1. **थेट उत्तर**: बियाण्याच्या आकारानुसार योग्य खोलीवर (३-५ सेंमी) आणि योग्य अंतरावर पेरणी केल्यास पिकाची वाढ जोमदार होते.\n\n"
                "2. **वैज्ञानिक कारण**: जास्त खोल पेरल्यास बियाणे कुजते आणि उथळ पेरल्यास ओलावा मिळत नाही. दोन ओळींमधील योग्य अंतरामुळे पिकाला सूर्यप्रकाश चांगला मिळतो.\n\n"
                "3. **नियम**: गव्हासाठी २०-२२ सेंमी, हरभऱ्यासाठी ३०-४५ सेंमी अंतर ठेवावे. भात व भाजीपाल्यासाठी गादीवाफ्यावर (Raised bed) रोपवाटिका तयार करावी.\n\n"
                "4. **CropSense AI शिफारस**: आपल्या जमिनीसाठी योग्य पिकाच्या निवडीसाठी **Crop Recommendation** साधन वापरा."
            )
        else:
            return (
                "### Precision Sowing Methods, Spacing, Planting Depth & Nursery Culture:\n\n"
                "1. **Direct Guidance**: Calibrated seed placement at depths of 2.5–5.0 cm with precision row spacing boosts seedling emergence by 25% compared to broadcast scattering.\n\n"
                "2. **Agronomic Principle**: Excessive seeding depth exhausts endosperm starch reserves prior to photosynthetic emergence; sub-surface shallow sowing risks desiccation and avian predation.\n\n"
                "3. **Standard Geometry Rules**:\n"
                "   - **Seeding Depth**: Approximately 2.5–3 times seed diameter (Wheat: 4–5 cm; Mustard/Millets: 2–3 cm; Chickpea: 5–7 cm).\n"
                "   - **Canopy Spacing**: Cereals: 20–22.5 cm row spacing; Pulses: 30–45 cm; Cotton: 90–120 cm row x 45–60 cm plant spacing.\n"
                "   - **Raised Nursery Beds**: Prepare 15 cm elevated raised beds with solarized soil for transplant crops (Tomato, Paddy, Chilli); transplant robust 21–25 day-old seedlings.\n\n"
                "4. **Advantages & Limitations**: Line sowing enables tractor-drawn intercultural mechanical weeding. Limitation: Requires seed-cum-fertilizer drill machinery calibration.\n\n"
                "5. **Precautions**: Water-stress ('harden') nursery seedlings 48 hours prior to transplanting to minimize field transplanting shock.\n\n"
                "6. **CropSense AI Tool**: Refer to the **Crop Recommendation** tool for targeted varietal seed specifications."
            )

    # ──────────────────────────────────────────────────────────────────────────
    # 10. GROWTH STAGES & STAGE-SPECIFIC CARE
    # ──────────────────────────────────────────────────────────────────────────
    if cid == "GROWTH_STAGES_MANAGEMENT":
        if lang == "hi":
            return (
                "### फसल वृद्धि की प्रमुख अवस्थाएं और अवस्था-विशिष्ट प्रबंधन:\n\n"
                "1. **सीधा उत्तर**: फसल के जीवनकाल में कुछ विशेष क्रांतिक अवस्थाएं (Critical Stages) होती हैं, जिन पर पानी या खाद की कमी होने पर स्थायी उपज हानि होती है।\n\n"
                "2. **प्रमुख अवस्थाएं और उनका प्रबंधन**:\n"
                "   - **ताज जड़ निकलना (CRI Stage - 21 दिन)**: गेहूं में सबसे महत्वपूर्ण; इस समय पहली सिंचाई और यूरिया की खुराक अनिवार्य है।\n"
                "   - **कल्ले फूटने की अवस्था (Tillering - 20-35 दिन)**: फसल के फैलाव का समय; पर्याप्त नमी और संतुलित नाइट्रोजन चाहिए।\n"
                "   - **बाली/फूल आने की अवस्था (Flowering - 50-70 दिन)**: परागण का समय; इस समय पानी की कमी से दाना नहीं बनता। तेज कीटनाशक स्प्रे से बचें।\n"
                "   - **दूधिया व दाना भरने की अवस्था (Milking / Grain Filling)**: पोटाश (MOP या 0:0:50) का महत्व बढ़ता है ताकि दाना चमकदार और वजनदार बने।\n\n"
                "3. **सावधानियां**: फूल आने के समय फसल में पानी का गंभीर भराव या सूखा दोनों दाना बनने को रोकते हैं।\n\n"
                "4. **CropSense AI टूल**: अपनी फसल की अवस्था के अनुसार पानी देने के लिए **Smart Irrigation** और खाद के लिए **Fertilizer Recommendation** टूल देखें।"
            )
        elif lang == "kn":
            return (
                "### ಬೆಳೆಯ ಬೆಳವಣಿಗೆಯ ಹಂತಗಳು ಮತ್ತು ನಿರ್ವಹಣೆ:\n\n"
                "1. **ಪ್ರಮುಖ ಹಂತಗಳು**:\n"
                "   - **ಸಸಿ ಹಂತ ಮತ್ತು ಕವಲೊಡೆಯುವ ಹಂತ**: ಆರಂಭಿಕ ಸಾರಜನಕ ಮತ್ತು ತೇವಾಂಶ ಅಗತ್ಯ.\n"
                "   - **ಹೂವಾಡುವ ಹಂತ**: ನೀರು ಮತ್ತು ಪೋಷಕಾಂಶಗಳ ಕೊರತೆಯಾಗದಂತೆ ನೋಡಿಕೊಳ್ಳಿ.\n"
                "   - **ಕಾಳು ಕಟ್ಟುವ ಹಂತ**: ಕಾಳು ದಪ್ಪಗಾಗಲು ಪೊಟ್ಯಾಶ್ ಮುಖ್ಯ.\n\n"
                "2. **CropSense AI ಸಲಹೆ**: ಸೂಕ್ತ ನೀರಾವರಿಗಾಗಿ **Smart Irrigation** ಸಾಧನ ಬಳಸಿ."
            )
        elif lang == "mr":
            return (
                "### पिकाच्या वाढीच्या महत्त्वाच्या अवस्था आणि व्यवस्थापन:\n\n"
                "1. **महत्त्वाच्या अवस्था**:\n"
                "   - **फुटवे फुटण्याची अवस्था (Tillering)**: नत्र खताचा हप्ता आणि ओलावा आवश्यक.\n"
                "   - **फुलोरा अवस्था (Flowering)**: या काळात पाण्याचा ताण पडू देऊ नये, कीटकनाशक फवारणी टाळावी.\n"
                "   - **दाणे भरण्याची अवस्था**: दाणे भरण्यासाठी पोटॅश खताचा (०:०:५०) वापर फायदेशीर ठरतो.\n\n"
                "2. **CropSense AI शिफारस**: योग्य सिंचनासाठी **Smart Irrigation** साधन वापरा."
            )
        else:
            return (
                "### Crop Phenological Growth Stages & Stage-Specific Interventions:\n\n"
                "1. **Direct Guidance**: Strategic crop care pivots on 'Critical Phenological Windows' where physiological water or nutrient deficit triggers irreversible yield penalties.\n\n"
                "2. **Phenological Stages & Agronomic Action**:\n"
                "   - **Crown Root Initiation (CRI in Cereals, 20–25 DAS)**: Irreversible root architecture branching; mandates first critical irrigation and top-dressed Nitrogen.\n"
                "   - **Active Tillering / Branching (25–45 DAS)**: Canopy expansion; ensures optimum effective ear-bearing culms.\n"
                "   - **Booting & Anthesis (Flowering, 60–75 DAS)**: Pollen viability; water stress induces floret sterility. Avoid broad-spectrum insecticides to safeguard honeybees.\n"
                "   - **Grain Milking to Dough (75–95 DAS)**: Starch translocation; foliar Potassium (0:0:50 @ 10g/L) maximizes grain test weight and prevents premature senescence.\n\n"
                "3. **Precautions**: Never subject cereal crops to moisture deficits during anthesis or early grain filling.\n\n"
                "4. **CropSense AI Tool**: Consult the **Smart Irrigation** module to align water delivery to your current growth stage."
            )

    # ──────────────────────────────────────────────────────────────────────────
    # 11. CLIMATE STRESS: HEATWAVE & FROST PROTECTION
    # ──────────────────────────────────────────────────────────────────────────
    if cid == "CLIMATE_HEATWAVE_FROST":
        if lang == "hi":
            return (
                "### मौसम की मार: पाला (Frost) और लू (Heatwave) से फसल सुरक्षा:\n\n"
                "1. **सीधा उत्तर**: तापमान 4°C से नीचे जाने पर पाला पौधों की कोशिकाओं को जमा देता है; वहीं 38°C से ऊपर लू चलने पर परागकण सूख जाते हैं। दोनों से बचाव संभव है।\n\n"
                "2. **पाला (Frost) से बचाव के उपाय**:\n"
                "   - **रात में हल्की सिंचाई**: पानी की विशिष्ट ऊष्मा (Specific Heat) अधिक होती है, जिससे खेत का तापमान 1-2°C बढ़ जाता है और पाले से बचाव होता है।\n"
                "   - **खेत की मेड़ों पर धुआं करना**: शाम के समय कचरा या पराली जलाकर धुआं करें ताकि गर्म हवा की चादर बन जाए।\n"
                "   - **सल्फर स्प्रे**: 0.1% गंधक का तेजाब (1 मिली सल्फ्यूरिक एसिड प्रति लीटर) या घुलनशील सल्फर का छिड़काव करें।\n\n"
                "3. **लू (Heatwave) से बचाव के उपाय**:\n"
                "   - स्प्रिंकलर या ड्रिप से बार-बार हल्की सिंचाई करें।\n"
                "   - मिट्टी की नमी बचाने के लिए पुआल या पत्तों की मल्चिंग करें।\n"
                "   - पौधों की सहनशीलता बढ़ाने के लिए पोटैशियम नाइट्रेट (13:0:45 @ 10 ग्राम/लीटर) का छिड़काव करें।\n\n"
                "4. **CropSense AI टूल**: आगामी 7 दिनों के मौसम और तापमान पूर्वानुमान के लिए **Weather** पेज देखें।"
            )
        elif lang == "kn":
            return (
                "### ಹಿಮಪಾತ (Frost) ಮತ್ತು ಬಿಸಿಗಾಳಿ (Heatwave) ಯಿಂದ ಬೆಳೆ ರಕ್ಷಣೆ:\n\n"
                "1. **ಹಿಮಪಾತ ತಡೆಗಟ್ಟಲು**: ರಾತ್ರಿಯ ಸಮಯದಲ್ಲಿ ಬೆಳೆಗೆ ಲಘು ನೀರಾವರಿ ಮಾಡಿ ಮತ್ತು ಹೊಲದ ಬದುಗಳಲ್ಲಿ ಹೊಗೆ ಹಾಕಿ.\n"
                "2. **ಬಿಸಿಗಾಳಿ ತಡೆಗಟ್ಟಲು**: ಮಣ್ಣಿನ ಮೇಲೆ ಹೊದಿಕೆ (ಮಲ್ಚಿಂಗ್) ಮಾಡಿ ಮತ್ತು ತುಂತುರು ನೀರಾವರಿ ಮೂಲಕ ತಂಪು ಕಾಪಾಡಿ.\n\n"
                "3. **CropSense AI ಸಲಹೆ**: ಲೈವ್ ಹವಾಮಾನ ಮುನ್ಸೂಚನೆಗಾಗಿ **Weather** ಪುಟ ಪರಿಶೀಲಿಸಿ."
            )
        elif lang == "mr":
            return (
                "### थंडीची लाट/धुके (Frost) आणि उष्णतेची लाट (Heatwave) व्यवस्थापन:\n\n"
                "1. **थंडीपासून संरक्षण**: तापमान खूप खाली गेल्यास रात्री पिकाला हलके पाणी द्यावे किंवा शेताच्या बांधावर धूर करावा.\n"
                "2. **उष्णतेपासून संरक्षण**: आच्छादनाचा (मल्चिंग) वापर करावा आणि ठिबक/तुषारने हलके पाणी द्यावे.\n\n"
                "3. **CropSense AI शिफारस**: आगामी ७ दिवसांच्या हवामान अंदाजासाठी **Weather** पेज पहा."
            )
        else:
            return (
                "### Extreme Meteorological Stress: Frost & Heatwave Defense:\n\n"
                "1. **Direct Guidance**: Frost (<4°C) causes intracellular ice crystal formation that ruptures plant vascular cell walls. Heatwaves (>38°C) induce pollen sterility and rapid terminal desiccation. Both are actionable through cultural thermodynamics.\n\n"
                "2. **Frost Mitigation Protocols**:\n"
                "   - **Nocturnal Light Irrigation**: Taking advantage of water's high specific heat capacity (4.184 J/g°C), running light irrigation during midnight-to-dawn elevates microclimate soil boundary temperature by 1.5–2.5°C.\n"
                "   - **Thermal Smudge Smoke**: Generate dense, low-hanging smoke along windward field boundaries to trap terrestrial infrared radiation.\n"
                "   - **Foliar Cryo-Protectant**: Spray Soluble Sulfur (80% WP @ 2.5g/L) to lower cell freezing points.\n\n"
                "3. **Heatwave Mitigation Protocols**:\n"
                "   - Operate overhead micro-sprinklers during afternoon peaks for evaporative cooling.\n"
                "   - Apply foliar Potassium Nitrate (13:0:45 @ 10g/L) to preserve cellular turgor and stomatal conductance.\n"
                "   - Spread 5 t/ha organic straw mulch to cut sub-surface soil heating by 6–8°C.\n\n"
                "4. **CropSense AI Tool**: Track hourly wind velocity, humidity, and temperature anomalies on the **Weather** page."
            )

    # ──────────────────────────────────────────────────────────────────────────
    # 17. CHEMICAL INCOMPATIBILITY: ZINC SULPHATE + DAP
    # ──────────────────────────────────────────────────────────────────────────
    elif cid == "CHEMICAL_INCOMPATIBILITY_ZINC_DAP":
        if lang == "hi":
            return (
                "### रासायनिक असंगतता: जिंक सल्फेट और डीएपी (DAP) को कभी एक साथ न मिलाएं\n\n"
                "• **सीधा उत्तर (चेतावनी)**: **नहीं, जिंक सल्फेट और डीएपी (DAP) को कभी भी एक साथ या एक ही घोल में नहीं मिलाना चाहिए।**\n"
                "• **वैज्ञानिक कारण**: जब घुलनशील जिंक सल्फेट और डीएपी (फॉस्फेट) एक साथ आते हैं, तो वे तुरंत रासायनिक प्रतिक्रिया करके **अघुलनशील जिंक फॉस्फेट (Insoluble Zinc Phosphate)** का अवक्षेप (precipitate) बना लेते हैं। इसके कारण पौधों को न तो जिंक मिल पाता है और न ही फॉस्फोरस, जिससे दोनों खाद व्यर्थ हो जाती हैं।\n"
                "• **व्यावहारिक प्रयोग विधि (Practical Application)**:\n"
                "  1. बुवाई या रोपाई के समय डीएपी को बेसल डोज के रूप में मिट्टी में गहराई पर दें।\n"
                "  2. जिंक सल्फेट को डीएपी देने के कम से कम **१५ से २१ दिन बाद** अलग से मिट्टी में डालें, या फिर ३०-३५ दिन बाद जिंक सल्फेट (०.५%) + यूरिया (१%) का पर्णीय छिड़काव (foliar spray) करें।\n"
                "• **सावधानी**: टैंक मिक्स करते समय कभी भी फॉस्फेटिक खादों (DAP, SSP, 12:61:0, 19:19:19) के साथ सादा जिंक सल्फेट न मिलाएं। यदि छिड़काव में मिलाना आवश्यक हो, तो केवल **Chelated Zinc (Zn-EDTA 12%)** का ही प्रयोग करें।\n"
                "• **आवश्यक विवरण**: अपने खेत की मिट्टी परीक्षण रिपोर्ट और फसल की मौजूदा अवस्था की जांच करें।\n"
                "• **CropSense AI टूल**: सही खाद गणना के लिए **Fertilizer Recommendation** टूल का उपयोग करें।"
            )
        elif lang == "kn":
            return (
                "### ರಾಸಾಯನಿಕ ಹೊಂದಾಣಿಕೆಯಾಗದಿರುವಿಕೆ: ಜಿಂಕ್ ಸಲ್ಫೇಟ್ ಮತ್ತು ಡಿಎಪಿ (DAP) ಬೆರೆಸಬೇಡಿ\n\n"
                "• **ನೇರ ಉತ್ತರ (ಎಚ್ಚರಿಕೆ)**: **ಇಲ್ಲ, ಜಿಂಕ್ ಸಲ್ಫೇಟ್ ಮತ್ತು ಡಿಎಪಿ ರಸಗೊಬ್ಬರವನ್ನು ಎಂದಿಗೂ ಒಟ್ಟಿಗೆ ಬೆರೆಸಿ ಬಳಸಬಾರದು.**\n"
                "• **ವೈಜ್ಞಾನಿಕ ಕಾರಣ**: ಜಿಂಕ್ ಮತ್ತು ಡಿಎಪಿಯಲ್ಲಿರುವ ರಂಜಕ ಒಟ್ಟಿಗೆ ಸೇರಿದಾಗ ರಾಸಾಯನಿಕ ಕ್ರಿಯೆಯಾಗಿ ಕರಗದ **ಜಿಂಕ್ ಫಾಸ್ಫೇಟ್** ಉಂಟಾಗುತ್ತದೆ. ಇದರಿಂದ ಬೆಳೆಗಳಿಗೆ ಸತು ಮತ್ತು ರಂಜಕ ಎರಡೂ ಸಿಗದೆ ವ್ಯರ್ಥವಾಗುತ್ತದೆ.\n"
                "• **ಸರಿಯಾದ ವಿಧಾನ**:\n"
                "  1. ಬಿತ್ತನೆಯ ಸಮಯದಲ್ಲಿ ಡಿಎಪಿಯನ್ನು ಮಣ್ಣಿಗೆ ತಳಪಾಯವಾಗಿ ನೀಡಿ.\n"
                "  2. ಜಿಂಕ್ ಸಲ್ಫೇಟ್ ಅನ್ನು ಡಿಎಪಿ ನೀಡಿದ **೧೫-೨೦ ದಿನಗಳ ನಂತರ** ಪ್ರತ್ಯೇಕವಾಗಿ ಮಣ್ಣಿಗೆ ಕೊಡಿ ಅಥವಾ ಸಿಂಪರಣೆ ಮಾಡಿ.\n"
                "• **ಮುನ್ನೆಚ್ಚರಿಕೆ**: ದ್ರಾವಣ ತಯಾರಿಸುವಾಗ ಇವೆರಡನ್ನೂ ಬೆರೆಸಬೇಡಿ. ಅಗತ್ಯವಿದ್ದರೆ ಮಾತ್ರ ಕೀಲೇಟೆಡ್ ಜಿಂಕ್ (Zn-EDTA) ಬಳಸಿ.\n"
                "• **CropSense AI ಉಪಕರಣ**: ನಿಖರ ಗೊಬ್ಬರದ ಸಲಹೆಗಾಗಿ **Fertilizer Recommendation** ಪುಟವನ್ನು ಬಳಸಿ."
            )
        elif lang == "mr":
            return (
                "### रासायनिक विसंगतता: झिंक सल्फेट आणि डीएपी (DAP) एकत्र मिसळू नका\n\n"
                "• **थेट उत्तर (धोक्याची सूचना)**: **नाही, झिंक सल्फेट आणि डीएपी (DAP) खत कधीही एकत्र मिसळू नये किंवा एकाच वेळी फवारू नये.**\n"
                "• **वैज्ञानिक कारण**: झिंक आणि डीएपी मधील फॉस्फरस एकत्र आल्यास रासायनिक अभिक्रिया होऊन पाण्यात न विरघळणारे **झिंक फॉस्फेट (Insoluble Zinc Phosphate)** तयार होते. यामुळे पिकाला झिंक आणि स्फुरद (फॉस्फरस) दोन्हीही मिळत नाहीत व खत पूर्णपणे वाया जाते.\n"
                "• **योग्य कृती (Practical Application)**:\n"
                "  1. पेरणी/लागवडीच्या वेळी डीएपी जमिनीत द्यावे.\n"
                "  2. झिंक सल्फेट हे डीएपी दिल्यानंतर कमीत कमी **१५ ते २१ दिवसांनी** जमिनीत द्यावे किंवा उभ्या पिकावर झिंक सल्फेट (०.५%) ची स्वतंत्र फवारणी करावी.\n"
                "• **खबरदारी**: खतांचे द्रावण करताना डीएपी/फॉस्फेटिक खतांमध्ये साधे झिंक सल्फेट मिसळू नका. फवारणीसाठी एकत्र करायचे असल्यास फक्त **चिलेटेड झिंक (Zn-EDTA 12%)** वापरावे.\n"
                "• **माहिती आवश्यक**: आपल्या जमिनीचा प्रकार व पिकाची वाढीची अवस्था तपासा.\n"
                "• **CropSense AI साधन**: संतुलित खतांच्या मात्रेसाठी **Fertilizer Recommendation** टूलचा वापर करा."
            )
        else:
            return (
                "### Chemical Incompatibility Warning: Do NOT Mix Zinc Sulphate with DAP\n\n"
                "• **Direct Answer (Critical Precaution)**: **No, under no circumstances should you mix Zinc Sulphate (ZnSO₄) and Di-Ammonium Phosphate (DAP) together.**\n"
                "• **Agronomic & Chemical Explanation**: When water-soluble Zinc Sulphate comes into direct contact with phosphate ions from DAP, an irreversible chemical reaction takes place, precipitating insoluble **Zinc Phosphate [Zn₃(PO₄)₂]**. This precipitation binds both nutrients into an insoluble mineral salt, rendering both zinc and phosphorus unavailable to crop roots.\n"
                "• **Practical Safe Application Protocol**:\n"
                "  1. **Split Basal Soil Placement**: Apply DAP as the basal phosphatic fertilizer at sowing or transplanting as recommended for the crop.\n"
                "  2. **Temporal Separation**: Apply soil Zinc Sulphate separately (typically at least **15 to 21 days later** or as per soil test recommendations), or apply as a foliar spray at the vegetative stage according to university/label recommendations.\n"
                "  3. **Chelated Alternative**: If tank-mixing zinc with a phosphatic liquid fertilizer is necessary, use **Chelated Zinc (Zn-EDTA 12%)** in accordance with product label directions to prevent phosphate precipitation.\n"
                "• **Field Precautions**: Never perform jar or tank mixes of plain zinc sulphate with phosphatic fertilizers (SSP, DAP, 12:61:0, or 19:19:19). Consult product labels before combining fertilizers.\n"
                "• **CropSense AI Tool**: Verify recommended macro and micronutrient requirements in the **Fertilizer Recommendation** module."
            )

    # ──────────────────────────────────────────────────────────────────────────
    # 18. SPRAY SAFETY: POLLINATORS, FLOWERING & MIDDAY SUN
    # ──────────────────────────────────────────────────────────────────────────
    elif cid == "SPRAY_SAFETY_POLLINATORS_MIDDAY":
        if lang == "hi":
            return (
                "### कीटनाशक छिड़काव सुरक्षा: दोपहर की धूप और फूलों की अवस्था में छिड़काव से बचें\n\n"
                "• **सीधा उत्तर (गंभीर चेतावनी)**: **नहीं, दोपहर की तेज धूप में और फसल में फूल आने की अवस्था (Flowering Stage) में रासायनिक कीटनाशकों का अंधाधुंध छिड़काव कभी न करें।**\n"
                "• **वैज्ञानिक व सुरक्षा कारण**:\n"
                "  1. **परागणकों (मधुमक्खियों) की सुरक्षा**: फूल आने पर मधुमक्खियां व मित्र कीट परागण (pollination) के लिए सक्रिय रहते हैं। कीटनाशक से वे मर जाते हैं, जिससे परागण रुक जाता है और फसल में फल/दाने नहीं बनते (उत्पादन भारी गिरता है)।\n"
                "  2. **पत्तियों का झुलसना (Phytotoxicity)**: दोपहर की तेज धूप (उच्च तापमान) में कीटनाशक के घोल की बूंदें लेंस की तरह काम करती हैं, जिससे पत्तियां और फूल जल जाते हैं, और दवा वाष्पित होकर उड़ जाती है।\n"
                "• **छिड़काव का सही समय और नियम**:\n"
                "  1. **सही समय**: कीटनाशक का छिड़काव हमेशा **सुबह जल्दी (८ से १० बजे से पहले)** या **शाम के समय (४ बजे के बाद)** करें, जब मधुमक्खियों की गतिविधि कम हो और हवा शांत हो।\n"
                "  2. **फूलों की अवस्था में**: यदि बहुत जरूरी हो, तो केवल मधुमक्खी-सुरक्षित जैविक कीटनाशक (जैसे नीम का तेल ५ मिली/लीटर) या अनुशंसित सुरक्षित रसायन का उपयोग केवल शाम को ही करें।\n"
                "• **सुरक्षा सावधानियां**: छिड़काव करते समय सुरक्षा किट, मास्क और दस्ताने पहनें। हवा की विपरीत दिशा में कभी छिड़काव न करें।\n"
                "• **CropSense AI टूल**: आगामी हवा और तापमान की स्थिति जांचने के लिए **Weather** पेज देखें।"
            )
        elif lang == "kn":
            return (
                "### ಕೀಟನಾಶಕ ಸಿಂಪರಣೆ ಸುರಕ್ಷತೆ: ಮಧ್ಯಾಹ್ನದ ಬಿಸಿಲು ಮತ್ತು ಹೂ ಬಿಡುವ ಹಂತದಲ್ಲಿ ಸಿಂಪಡಿಸಬೇಡಿ\n\n"
                "• **ನೇರ ಉತ್ತರ (ಎಚ್ಚರಿಕೆ)**: **ಇಲ್ಲ, ಮಧ್ಯಾಹ್ನದ ಕಡುಬಿಸಿಲಿನಲ್ಲಿ ಮತ್ತು ಬೆಳೆ ಹೂ ಬಿಡುವ ಹಂತದಲ್ಲಿ ರಾಸಾಯನಿಕ ಕೀಟನಾಶಕಗಳನ್ನು ಸಿಂಪಡಿಸಬಾರದು.**\n"
                "• **ಕಾರಣಗಳು**:\n"
                "  1. **ಪರಾಗಸ್ಪರ್ಶಕಗಳ ರಕ್ಷಣೆ**: ಹೂ ಬಿಡುವಾಗ ಜೇನುನೊಣಗಳು ಪರಾಗಸ್ಪರ್ಶಕ್ಕೆ ಬರುತ್ತವೆ. ಕೀಟನಾಶಕದಿಂದ ಅವು ಸತ್ತರೆ ಪರಾಗಸ್ಪರ್ಶ ಕುಂಠಿತಗೊಂಡು ಇಳುವರಿ ಗಣನೀಯವಾಗಿ ಕುಸಿಯುತ್ತದೆ.\n"
                "  2. **ಬೆಳೆ ಸುಡುವಿಕೆ**: ಮಧ್ಯಾಹ್ನದ ಬಿಸಿಲಿನಲ್ಲಿ ಔಷಧ ಸಿಂಪಡಿಸಿದರೆ ಹೂವುಗಳು ಮತ್ತು ಎಲೆಗಳು ಸುಟ್ಟುಹೋಗುತ್ತವೆ (Phytotoxicity).\n"
                "• **ಸರಿಯಾದ ವಿಧಾನ**:\n"
                "  - ಸಿಂಪರಣೆಯನ್ನು ಯಾವಾಗಲೂ **ಬೆಳಿಗ್ಗೆ ಬೇಗನೆ ಅಥವಾ ಸಂಜೆ ೪ ಗಂಟೆಯ ನಂತರ** ಗಾಳಿ ಶಾಂತವಾಗಿದ್ದಾಗ ಮಾಡಿ.\n"
                "• **CropSense AI ಉಪಕರಣ**: ಗಾಳಿಯ ವೇಗ ಮತ್ತು ತಾಪಮಾನ ತಿಳಿಯಲು **Weather** ಪುಟವನ್ನು ನೋಡಿ."
            )
        elif lang == "mr":
            return (
                "### कीटकनाशक फवारणी सुरक्षा: दुपारचे कडक ऊन व फुलोरा अवस्थेत फवारणी टाळा\n\n"
                "• **थेट उत्तर (महत्त्वाची सावधानता)**: **नाही, दुपारच्या कडक उन्हात आणि पिकाच्या फुलोरा अवस्थेत (Flowering) रासायनिक कीटकनाशकांची फवारणी करू नये.**\n"
                "• **वैज्ञानिक व पर्यावरणीय कारणे**:\n"
                "  1. **मधमाशा व परागीभवन संरक्षण**: फुलोरा अवस्थेत मधमाशा परागीभवनासाठी शेतात सक्रिय असतात. कीटकनाशकांच्या फवारणीमुळे मधमाशा नष्ट होऊन परागीभवन थांबते, ज्यामुळे फळधारणा व दाणे भरणे बाधित होऊन उत्पादनात मोठी घट होऊ शकते.\n"
                "  2. **पिकाला इजा (Phytotoxicity)**: दुपारच्या तीव्र उन्हात फवारणी केल्यास पाण्याचे बाष्पीभवन वेगाने होते आणि औषधाच्या तीव्रतेमुळे फुले व कोवळी पाने करपू शकतात (स्कॉर्चिंग).\n"
                "• **फवारणीचे योग्य नियम**:\n"
                "  1. **वेळ**: फवारणी नेहमी **सकाळी शांत वातावरणात (१० च्या आधी)** किंवा **संध्याकाळी (४ नंतर)** करावी.\n"
                "  2. **फुलोरा व्यवस्थापन**: फुलोऱ्याच्या काळात तीव्र कीटकनाशकांऐवजी जैविक/मित्रकीट-सुरक्षित पर्याय (उदा. लेबलनुसार शिफारस केलेले निंबोळी अर्क) किंवा संध्याकाळी आवश्यकतेनुसारच तज्ज्ञांच्या सल्ल्याने फवारणी करावी.\n"
                "• **सुरक्षा सूचना**: फवारणी करताना लेबलवरील सूचनांचे तंतोतंत पालन करा, सुरक्षा किट वापरा आणि वाऱ्याच्या उलट दिशेने फवारणी करू नका.\n"
                "• **CropSense AI साधन**: फवारणी योग्य हवामानाचा अंदाज घेण्यासाठी **Weather** पेज तपासा."
            )
        else:
            return (
                "### Pesticide Spray Safety: Strictly Avoid Midday Sun and Flowering Stage\n\n"
                "• **Direct Guidance (Critical Safety Advisory)**: **No, you must never spray chemical pesticides during intense midday sun or indiscriminately on open flowering crops.**\n"
                "• **Agronomic, Toxicological & Biological Rationale**:\n"
                "  1. **Pollinator Protection**: Honeybees and native wild pollinators actively forage during flowering and sunshine hours. Broad-spectrum insecticides cause severe acute pollinator mortality, suppressing cross-pollination and leading to poor fruit/grain set and significant yield decline.\n"
                "  2. **Phytotoxicity & Chemical Degradation**: Under midday high temperatures and direct sunlight, rapid droplet evaporation leaves concentrated chemical deposits that can cause foliar scorching, leaf tip burn, and flower abortion.\n"
                "• **Standard Operating Spray Protocols**:\n"
                "  1. **Optimal Windows**: Schedule foliar applications during **calm early morning hours (before 10:00 AM)** or **late afternoon/early evening (after 4:00 PM)** when temperatures are moderate and pollinator foraging is minimal.\n"
                "  2. **Flowering Stage Strategy**: Avoid spraying toxic synthetic insecticides during peak anthesis. If pest pressure crosses the economic threshold, prioritize pollinator-safe biological alternatives or apply recommended formulations after dusk in consultation with local agricultural extension.\n"
                "• **Safety & Protection**: Always follow approved product label instructions for exact crop-specific dosages, pre-harvest intervals (PHI), and safety precautions. Wear recommended PPE.\n"
                "• **CropSense AI Tool**: Check ambient wind speed, temperature, and precipitation forecasts on the **Weather** page before mixing tanks."
            )

    # ──────────────────────────────────────────────────────────────────────────
    # FALLBACK FOR OTHER CONCEPTS
    # ──────────────────────────────────────────────────────────────────────────
    if lang == "hi":
        return (
            "### कृषि परामर्श और वैज्ञानिक मार्गदर्शन:\n\n"
            "• **सीधा उत्तर**: सही कृषि पद्धतियों, संतुलित खाद, उचित बीज और समयबद्ध सिंचाई से पैदावार बढ़ाई जा सकती है।\n"
            "• **व्यावहारिक सुझाव**: अपनी मिट्टी परीक्षण रिपोर्ट और फसल की वृद्धि अवस्था के अनुसार कदम उठाएं।\n"
            "• **CropSense AI टूल**: विशेष गणना और सुझावों के लिए साइडबार में दिए गए संबंधित टूल्स का उपयोग करें।"
        )
    elif lang == "kn":
        return (
            "### ಕೃಷಿ ಮಾರ್ಗದರ್ಶನ:\n\n"
            "• **ಸಲಹೆ**: ಉತ್ತಮ ಇಳುವರಿಗಾಗಿ ಮಣ್ಣು ಪರೀಕ್ಷೆ, ಸಮತೋಲಿತ ರಸಗೊಬ್ಬರ ಮತ್ತು ಸಮಯೋಚಿತ ನೀರಾವರಿ ಪದ್ಧತಿಗಳನ್ನು ಅನುಸರಿಸಿ.\n"
            "• **CropSense AI ಉಪಕರಣ**: ನಿಖರ ಲೆಕ್ಕಾಚಾರಕ್ಕಾಗಿ ಸೈಡ್‌ಬಾರ್‌ನಲ್ಲಿರುವ ಸೂಕ್ತ ಸಾಧನ ಬಳಸಿ."
        )
    elif lang == "mr":
        return (
            "### कृषी सल्ला व मार्गदर्शन:\n\n"
            "• **थेट उत्तर**: पिकाच्या चांगल्या उत्पादनासाठी माती परीक्षण, वेळेवर खते आणि योग्य पाणी व्यवस्थापन आवश्यक आहे.\n"
            "• **CropSense AI साधन**: अचूक मार्गदर्शनासाठी साइडबारमधील साधनांचा वापर करा."
        )
    else:
        return (
            "### Comprehensive Agronomic Advisory:\n\n"
            "• **Direct Guidance**: Calibrate agricultural interventions according to soil physical structure, crop phenology, and ambient meteorological trends.\n"
            "• **Actionable Advice**: Integrate balanced nutrition and prophylactic pest protection.\n"
            "• **CropSense AI Recommendation**: Consult the dedicated modules in the sidebar for localized empirical predictions."
        )
