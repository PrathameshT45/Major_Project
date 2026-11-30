"""
CropSense AI — Multilingual NLP Agricultural Intelligence Service
Provides intelligent question understanding, context awareness, and actionable
agricultural domain responses in English, Hindi, Kannada, and Marathi.

Features:
- 7 core agricultural intents: crop_recommendation, disease_detection, irrigation,
  soil, weather, fertilizer, yield
- Multi-token phrase matching, misspelling normalization, and synonym recognition
- Intent prioritization and disambiguation for overlapping agricultural terms (e.g. soil vs fertilizer vs nitrogen)
- Multi-turn conversation context tracking for follow-up questions
- Actionable, direct agronomic advice (low nitrogen, yellow leaves, NPK 19:19:19 vs urea, soil fertility, etc.)
- Integration with live weather service for real-time location inquiries
- Robust fallback for unsupported non-agricultural questions
- 100% offline rule-based knowledge engine; optional Gemini enhancement when configured
"""

import asyncio
import logging
import os
import re
from typing import Any

import httpx

from app.services.agricultural_concepts import detect_concept_action
from app.services.agricultural_knowledge import (
    AgriculturalContext,
    extract_agricultural_context,
    generate_crop_knowledge_response,
    generate_disease_knowledge_response,
    generate_irrigation_knowledge_response,
    generate_soil_knowledge_response,
    generate_fertilizer_knowledge_response,
    generate_yield_knowledge_response,
    generate_general_agri_response,
    generate_contextual_followup_response,
    generate_conceptual_distinction_response,
)

logger = logging.getLogger(__name__)

GOOGLE_AI_API_KEY = os.getenv("GOOGLE_AI_API_KEY", "")
GEMINI_API_URL = "https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent"
NLP_TIMEOUT_SECONDS = 15.0

SUPPORTED_LANGUAGES: tuple[str, ...] = ("en", "hi", "kn", "mr")

# ─── 1. Canonical Intent Keywords (Preserved for compatibility) ───────────────

INTENT_KEYWORDS: dict[str, dict[str, list[str]]] = {
    "crop_recommendation": {
        "en": ["which crop", "what crop", "grow", "plant", "sow", "cultivate", "best crop", "suggest crop"],
        "kn": ["ಯಾವ ಬೆಳೆ", "ಬೆಳೆ ಬೆಳೆ", "ಯಾವ ಬೆಳೆ ಹಾಕಲಿ", "ಬೆಳೆ ಆಯ್ಕೆ", "ಬೆಳೆ"],
        "mr": ["कोणते पीक", "काय पेरावे", "कोणते पीक लावावे", "पीक", "शेती"],
        "hi": ["कौन सी फसल", "क्या फसल", "उगाएं", "बुवाई", "फसल सुझाव", "फसल"],
    },
    "disease_detection": {
        "en": ["disease", "yellow", "spots", "leaves", "fungus", "pest", "infection", "blight", "wilt", "rust", "caterpillar", "borer", "bollworm", "aphid", "whitefly"],
        "kn": ["ರೋಗ", "ಹಳದಿ", "ಎಲೆ", "ಶಿಲೀಂಧ್ರ", "ಕೀಟ", "ನಿಂಬಿ", "ಹುಳು", "ಕಾಯಿಕೊರಕ"],
        "mr": ["रोग", "पिवळी", "पाने", "बुरशी", "कीड", "डाग", "बोंडअळी", "अळी", "खोडकीड", "मावा", "तुडतुडे"],
        "hi": ["रोग", "बीमारी", "पीला", "पत्ती", "फ़ंगस", "कीट", "संक्रमण", "ब्लाइट", "सुंडी", "इल्ली", "छेदक", "माहू"],
    },
    "irrigation": {
        "en": ["irrigate", "irrigation", "water", "watering", "drip", "sprinkler", "moisture"],
        "kn": ["ನೀರು", "ನೀರಾವರಿ", "ನೀರಾಡಿ", "ಸಿಂಚನ", "ನೀರಾಡಬೇಕೆ"],
        "mr": ["पाणी", "सिंचन", "पाणी द्यावे", "ड्रिप", "ओलावा"],
        "hi": ["सिंचाई", "सिचाई", "जल देना", "पानी", "नमी", "सिंचन"],
    },
    "soil": {
        "en": ["soil", "ph", "nitrogen", "phosphorus", "potassium", "npk", "fertility", "compost"],
        "kn": ["ಮಣ್ಣು", "ಮಣ್ಣಿನ", "ಫಲವತ್ತತೆ", "ಪೋಷಕಾಂಶ", "ಗೊಬ್ಬರ"],
        "mr": ["माती", "जमीन", "सुपीकता", "खत", "पोषण"],
        "hi": ["मिट्टी", "मृदा", "जमीन", "भूमि", "pH", "नाइट्रोजन", "फॉस्फोरस", "पोटैशियम"],
    },
    "weather": {
        "en": ["weather", "rain", "temperature", "humidity", "forecast", "climate", "monsoon"],
        "kn": ["ಮಳೆ", "ಹವಾಮಾನ", "ತಾಪಮಾನ", "ಮುಂಗಾರು", "ಬಿಸಿಲು"],
        "mr": ["पाऊस", "हवामान", "तापमान", "मान्सून", "ऊन"],
        "hi": ["मौसम", "बारिश", "तापमान", "आर्द्रता", "पूर्वानुमान"],
    },
    "fertilizer": {
        "en": ["fertilizer", "urea", "dap", "npk", "manure", "compost", "nutrients"],
        "kn": ["ಗೊಬ್ಬರ", "ರಸಾಯನಿಕ", "ಯೂರಿಯಾ", "ಡಿಎಪಿ", "ಪೋಷಕ"],
        "mr": ["खत", "युरिया", "डीएपी", "रासायनिक", "सेंद्रिय"],
        "hi": ["खाद", "यूरिया", "डैप", "एनपीके", "जैविक", "उर्वरक"],
    },
    "yield": {
        "en": ["yield", "production", "harvest", "output", "productivity", "tonnes", "kg"],
        "kn": ["ಇಳುವರಿ", "ಉತ್ಪಾದನ", "ಬೆಳೆ ಕೊಯ್ಲು", "ಟನ್"],
        "mr": ["उत्पादन", "कापणी", "टन", "किलो", "उत्पन्न"],
        "hi": ["उपज", "फसल उत्पादन", "फसल उपज", "कटाई", "उत्पादकता", "टन", "किग्रा", "पैदावार"],
    },
}

# ─── 2. Canonical Response Templates (Preserved for compatibility) ────────────

RESPONSE_TEMPLATES: dict[str, dict[str, str]] = {
    "crop_recommendation": {
        "en": (
            "To get a crop recommendation, please use the **Crop Recommendation** tool. "
            "It considers your location, soil type, and historical climate data to suggest "
            "suitable crops. Navigate to 'Crop Recommendation' in the sidebar for a "
            "data-driven suggestion specific to your district."
        ),
        "kn": (
            "ಬೆಳೆ ಶಿಫಾರಸು ಪಡೆಯಲು, ದಯವಿಟ್ಟು **ಬೆಳೆ ಶಿಫಾರಸು** ಸಾಧನ ಬಳಸಿ. "
            "ಇದು ನಿಮ್ಮ ಸ್ಥಳ, ಮಣ್ಣಿನ ಪ್ರಕಾರ ಮತ್ತು ಹವಾಮಾನ ಡೇಟಾ ಆಧಾರದ ಮೇಲೆ "
            "ಸೂಕ್ತ ಬೆಳೆಗಳನ್ನು ಸೂಚಿಸುತ್ತದೆ. ಸೈಡ್‌ಬಾರ್‌ನಲ್ಲಿ 'ಬೆಳೆ ಶಿಫಾರಸು' ಗೆ ಹೋಗಿ."
        ),
        "mr": (
            "पीक शिफारस मिळवण्यासाठी, कृपया **पीक शिफारस** साधन वापरा. "
            "हे आपले स्थान, जमिनीचा प्रकार आणि हवामान डेटाच्या आधारे "
            "योग्य पिके सुचवते. साइडबारमध्ये 'पीक शिफारस' वर जा."
        ),
        "hi": (
            "फसल अनुशंसा प्राप्त करने के लिए कृपया **फसल अनुशंसा** टूल का उपयोग करें। "
            "यह आपके स्थान, मिट्टी के प्रकार और ऐतिहासिक जलवायु डेटा को ध्यान में रखकर "
            "उपयुक्त फसलें सुझाता है। साइडबार में 'फसल अनुशंसा' पर जाएँ।"
        ),
    },
    "disease_detection": {
        "en": (
            "To identify a plant disease, use the **Disease Detection** tool. "
            "Upload a clear photo of the affected leaves or plant parts. "
            "The AI model will analyze the image and suggest possible diseases "
            "along with treatment options. Early detection helps prevent spread."
        ),
        "kn": (
            "ಸಸ್ಯ ರೋಗ ಪತ್ತೆ ಮಾಡಲು, **ರೋಗ ಪತ್ತೆ** ಸಾಧನ ಬಳಸಿ. "
            "ರೋಗಪೀಡಿತ ಎಲೆಗಳ ಸ್ಪಷ್ಟ ಫೋಟೋ ಅಪ್‌ಲೋಡ್ ಮಾಡಿ. "
            "AI ಮಾಡೆಲ್ ಚಿತ್ರ ವಿಶ್ಲೇಷಿಸಿ ಸಂಭಾವ್ಯ ರೋಗಗಳು ಮತ್ತು ಚಿಕಿತ್ಸೆ ಸೂಚಿಸುತ್ತದೆ."
        ),
        "mr": (
            "वनस्पती रोग ओळखण्यासाठी, **रोग ओळख** साधन वापरा. "
            "बाधित पानांचा स्पष्ट फोटो अपलोड करा. "
            "AI मॉडेल प्रतिमा विश्लेषण करून संभाव्य रोग आणि उपचार सुचवेल."
        ),
        "hi": (
            "पौधे का रोग पहचानने के लिए **रोग पहचान** टूल का उपयोग करें। "
            "प्रभावित पत्तियों या पौधे के हिस्सों की साफ़ तस्वीर अपलोड करें। "
            "AI मॉडल छवि का विश्लेषण करेगा और संभावित रोगों तथा उपचार विकल्पों को सुझाएगा। "
            "समय रहते पहचान करने से रोग फैलने से रोका जा सकता है।"
        ),
    },
    "irrigation": {
        "en": (
            "For irrigation advice, use the **Smart Irrigation** tool. "
            "It considers current weather forecasts, rain probability, and crop growth stage "
            "to tell you whether to irrigate today or wait. "
            "In general, avoid irrigating when rain is expected within 12 hours."
        ),
        "kn": (
            "ನೀರಾವರಿ ಸಲಹೆಗೆ, **ಸ್ಮಾರ್ಟ್ ನೀರಾವರಿ** ಸಾಧನ ಬಳಸಿ. "
            "ಇದು ಪ್ರಸ್ತುತ ಹವಾಮಾನ ಮತ್ತು ಬೆಳೆ ಹಂತ ಆಧಾರದ ಮೇಲೆ ನೀರಾಡಬೇಕೋ ಎಂದು ತಿಳಿಸುತ್ತದೆ. "
            "ಮಳೆ ನಿರೀಕ್ಷಿತವಾದಾಗ ನೀರಾವರಿ ಮಾಡಬೇಡಿ."
        ),
        "mr": (
            "सिंचनाच्या सल्ल्यासाठी, **स्मार्ट सिंचन** साधन वापरा. "
            "हे सध्याचे हवामान आणि पावसाची शक्यता लक्षात घेऊन सांगते "
            "आज पाणी द्यायचे की नाही ते. पाऊस येणार असेल तेव्हा सिंचन टाळा."
        ),
        "hi": (
            "सिंचाई सलाह के लिए **स्मार्ट सिंचाई** टूल का उपयोग करें। "
            "यह मौजूदा मौसम पूर्वानुमान, बारिश की संभावना और फसल की वृद्धि अवस्था को ध्यान में रखते हुए बताता है "
            "कि आज पानी देना चाहिए या प्रतीक्षा करनी चाहिए। "
            "सामान्यतः जब 12 घंटे में बारिश की उम्मीद हो तो सिंचाई न करें।"
        ),
    },
    "soil": {
        "en": (
            "Soil health is crucial for good yields. Key parameters include:\n"
            "• **N-P-K**: Nitrogen (leafy growth), Phosphorus (root/flower), Potassium (fruit quality)\n"
            "• **pH**: Most crops prefer 6.0–7.0. Test your soil regularly.\n"
            "• **Organic matter**: Use compost or green manure to improve structure.\n"
            "Use the **Crop Recommendation** or **Fertilizer Recommendation** tools for soil-specific advice."
        ),
        "kn": (
            "ಉತ್ತಮ ಇಳುವರಿಗೆ ಮಣ್ಣಿನ ಆರೋಗ್ಯ ಮುಖ್ಯ. ಪ್ರಮುಖ ಅಂಶಗಳು:\n"
            "• **ಎನ್-ಪಿ-ಕೆ**: ಸಾರಜನಕ, ರಂಜಕ, ಪೊಟ್ಯಾಸಿಯಮ್\n"
            "• **pH**: ಹೆಚ್ಚಿನ ಬೆಳೆಗಳಿಗೆ 6.0–7.0 ಸೂಕ್ತ\n"
            "ಮಣ್ಣು-ವಿಶಿಷ್ಟ ಸಲಹೆಗಾಗಿ **ಬೆಳೆ ಶಿಫಾರಸು** ಸಾಧನ ಬಳಸಿ."
        ),
        "mr": (
            "चांगल्या उत्पादनासाठी जमिनीचे आरोग्य महत्त्वाचे आहे. मुख्य घटक:\n"
            "• **N-P-K**: नायट्रोजन, फॉस्फरस, पोटॅशियम\n"
            "• **pH**: बहुतेक पिकांसाठी 6.0–7.0 योग्य\n"
            "जमीन-विशिष्ट सल्ल्यासाठी **पीक शिफारस** साधन वापरा."
        ),
        "hi": (
            "अच्छी फसल उपज के लिए मिट्टी का स्वास्थ्य बहुत ज़रूरी है। मुख्य पैरामीटर:\n"
            "• **N-P-K**: नाइट्रोजन (पत्तियों की वृद्धि), फॉस्फोरस (जड़/फूल), पोटैशियम (फल की गुणवत्ता)\n"
            "• **pH**: अधिकांश फसलों के लिए 6.0–7.0 उपयुक्त है। नियमित रूप से मिट्टी की जाँच करें।\n"
            "• **जैविक पदार्थ**: कम्पोस्ट या हरी खाद से मिट्टी की बनावट सुधारें।\n"
            "मिट्टी-विशिष्ट सलाह के लिए **फसल अनुशंसा** या **उर्वरक अनुशंसा** टूल का उपयोग करें।"
        ),
    },
    "weather": {
        "en": (
            "For weather information, check the **Weather** page. "
            "It shows current temperature, humidity, wind speed, and a 7-day forecast. "
            "You can enter your location to get local weather data. "
            "Weather insights on the dashboard also show rain warnings and irrigation advice."
        ),
        "kn": (
            "ಹವಾಮಾನ ಮಾಹಿತಿಗಾಗಿ, **ಹವಾಮಾನ** ಪುಟ ನೋಡಿ. "
            "ಇದು ಪ್ರಸ್ತುತ ತಾಪಮಾನ, ಆರ್ದ್ರತೆ, ಗಾಳಿ ವೇಗ ಮತ್ತು 7 ದಿನಗಳ ಮುನ್ಸೂಚನೆ ತೋರಿಸುತ್ತದೆ."
        ),
        "mr": (
            "हवामान माहितीसाठी, **हवामान** पृष्ठ पहा. "
            "हे सध्याचे तापमान, आर्द्रता, वाऱ्याचा वेग आणि 7 दिवसाचा अंदाज दाखवते."
        ),
        "hi": (
            "मौसम जानकारी के लिए **मौसम** पेज देखें। "
            "यह मौजूदा तापमान, आर्द्रता, हवा की गति और 7-दिन का पूर्वानुमान दिखाता है। "
            "आप अपना स्थान दर्ज करके स्थानीय मौसम डेटा देख सकते हैं। "
            "डैशबोर्ड पर मौसम संकेत बारिश की चेतावनी और सिंचाई सलाह भी दिखाते हैं।"
        ),
    },
    "fertilizer": {
        "en": (
            "For fertilizer recommendations, use the **Fertilizer Recommendation** tool. "
            "Enter your soil parameters (N, P, K, pH), crop type, and environmental conditions. "
            "The AI model will suggest the most suitable fertilizer for your situation. "
            "Always follow local agricultural guidelines for application rates."
        ),
        "kn": (
            "ರಸಗೊಬ್ಬರ ಶಿಫಾರಸಿಗಾಗಿ, **ರಸಗೊಬ್ಬರ ಶಿಫಾರಸು** ಸಾಧನ ಬಳಸಿ. "
            "ನಿಮ್ಮ ಮಣ್ಣಿನ ಪ್ಯಾರಾಮೀಟರ್‌ಗಳು ಮತ್ತು ಬೆಳೆ ಪ್ರಕಾರ ನಮೂದಿಸಿ. "
            "AI ಮಾಡೆಲ್ ಸೂಕ್ತ ರಸಗೊಬ್ಬರ ಸೂಚಿಸುತ್ತದೆ."
        ),
        "mr": (
            "खत शिफारससाठी, **खत शिफारस** साधन वापरा. "
            "आपल्या जमिनीचे मापदंड आणि पिकाचा प्रकार प्रविष्ट करा. "
            "AI मॉडेल योग्य खत सुचवेल."
        ),
        "hi": (
            "उर्वरक अनुशंसा के लिए **उर्वरक अनुशंसा** टूल का उपयोग करें। "
            "अपनी मिट्टी के N, P, K और pH मान, फसल प्रकार तथा पर्यावरणीय स्थिति दर्ज करें। "
            "AI मॉडल आपके लिए सबसे उपयुक्त उर्वरक सुझाएगा। "
            "स्थानीय कृषि दिशानिर्देशों के अनुसार प्रयोग मात्रा निर्धारित करें।"
        ),
    },
    "yield": {
        "en": (
            "To estimate your expected crop yield, use the **Yield Prediction** tool. "
            "It uses historical data from your state, district, crop, and season "
            "to predict yield per area. Note: predictions are estimates based on "
            "historical patterns and may vary based on actual field conditions."
        ),
        "kn": (
            "ನಿಮ್ಮ ಬೆಳೆ ಇಳುವರಿ ಅಂದಾಜು ಮಾಡಲು, **ಇಳುವರಿ ಮುನ್ಸೂಚನೆ** ಸಾಧನ ಬಳಸಿ. "
            "ಇದು ನಿಮ್ಮ ರಾಜ್ಯ, ಜಿಲ್ಲೆ, ಬೆಳೆ ಮತ್ತು ಋತು ಆಧಾರದ ಮೇಲೆ ಇಳುವರಿ ಅಂದಾಜು ಮಾಡುತ್ತದೆ."
        ),
        "mr": (
            "आपल्या पिकाच्या उत्पादनाचा अंदाज घेण्यासाठी, **उत्पादन अंदाज** साधन वापरा. "
            "हे आपले राज्य, जिल्हा, पीक आणि हंगाम यांच्या आधारे उत्पादनाचा अंदाज लावते."
        ),
        "hi": (
            "अपनी फसल की अनुमानित उपज का पता लगाने के लिए **उपज पूर्वानुमान** टूल का उपयोग करें। "
            "यह आपके राज्य, ज़िला, फसल और मौसम के ऐतिहासिक डेटा का उपयोग करके प्रति क्षेत्र उपज का अनुमान लगाता है। "
            "ध्यान रखें: ये पूर्वानुमान ऐतिहासिक पैटर्न पर आधारित हैं और वास्तविक फील्ड परिस्थितियों के अनुसार बदल सकते हैं।"
        ),
    },
    "default": {
        "en": (
            "I'm here to help with your farming questions! CropSense AI offers:\n"
            "• **Crop Recommendation** – Find the best crop for your soil and climate\n"
            "• **Disease Detection** – Identify plant diseases from photos\n"
            "• **Yield Prediction** – Estimate your harvest\n"
            "• **Smart Irrigation** – Know when to water\n"
            "• **Fertilizer Advice** – Get the right fertilizer\n"
            "• **Weather** – Live weather for your location\n\n"
            "Please rephrase your question or use one of the specialized tools."
        ),
        "kn": (
            "ನಿಮ್ಮ ಕೃಷಿ ಪ್ರಶ್ನೆಗಳಿಗೆ ಸಹಾಯ ಮಾಡಲು ನಾನು ಇಲ್ಲಿ! CropSense AI ನೀಡುತ್ತದೆ:\n"
            "• **ಬೆಳೆ ಶಿಫಾರಸು** – ನಿಮ್ಮ ಮಣ್ಣಿಗೆ ಸೂಕ್ತ ಬೆಳೆ\n"
            "• **ರೋಗ ಪತ್ತೆ** – ಫೋಟೋ ಮೂಲಕ ರೋಗ ಗುರುತಿಸಿ\n"
            "• **ಇಳುವರಿ ಮುನ್ಸೂಚನೆ** – ನಿಮ್ಮ ಇಳುವರಿ ಅಂದಾಜು\n"
            "• **ಸ್ಮಾರ್ಟ್ ನೀರಾವರಿ** – ನೀರಾಡಬೇಕೆ ಎಂದು ತಿಳಿಯಿರಿ\n"
            "ದಯವಿಟ್ಟು ನಿಮ್ಮ ಪ್ರಶ್ನೆ ಮತ್ತೆ ಕೇಳಿ ಅಥವಾ ವಿಶೇಷ ಸಾಧನ ಬಳಸಿ."
        ),
        "mr": (
            "मी तुमच्या शेती प्रश्नांसाठी इथे आहे! CropSense AI देते:\n"
            "• **पीक शिफारस** – आपल्या जमिनीसाठी योग्य पीक\n"
            "• **रोग ओळख** – फोटोद्वारे रोग ओळखा\n"
            "• **उत्पादन अंदाज** – आपल्या कापणीचा अंदाज\n"
            "• **स्मार्ट सिंचन** – कधी पाणी द्यायचे ते जाणून घ्या\n"
            "कृपया तुमचा प्रश्न पुन्हा विचारा किंवा विशेष साधन वापरा."
        ),
        "hi": (
            "मैं आपके कृषि प्रश्नों में मदद करने के लिए यहाँ हूँ! CropSense AI प्रदान करता है:\n"
            "• **फसल अनुशंसा** – अपनी मिट्टी और जलवायु के लिए सबसे अच्छी फसल चुनें\n"
            "• **रोग पहचान** – तस्वीर से पौधे के रोग पहचानें\n"
            "• **उपज पूर्वानुमान** – अपनी फसल की उपज का अनुमान लगाएँ\n"
            "• **स्मार्ट सिंचाई** – जानें कब पानी देना है\n"
            "• **उर्वरक सलाह** – सही उर्वरक प्राप्त करें\n"
            "• **मौसम** – अपने स्थान का लाइव मौसम देखें\n\n"
            "कृपया अपना प्रश्न फिर से पूछें या किसी विशेष टूल का उपयोग करें।"
        ),
    },
}


# ─── 3. Farmer Misspellings and Phonetic Normalizations ───────────────────────

SPELLING_REPLACEMENTS: dict[str, str] = {
    # Fertilizer
    "feertilizer": "fertilizer",
    "fertilzer": "fertilizer",
    "fetilizer": "fertilizer",
    "fertlizer": "fertilizer",
    "ureea": "urea",
    "urya": "urea",
    "yuriya": "urea",
    "daap": "dap",
    "npk19": "npk 19:19:19",
    "npk19:19:19": "npk 19:19:19",
    "19:19:19": "npk 19:19:19",
    "19 19 19": "npk 19:19:19",
    "fertilsier": "fertilizer",
    "fertliser": "fertilizer",
    # Irrigation
    "irigation": "irrigation",
    "erigation": "irrigation",
    "irrigatin": "irrigation",
    "irigate": "irrigate",
    "waterin": "watering",
    "watring": "watering",
    # Disease
    "desease": "disease",
    "decease": "disease",
    "desese": "disease",
    "disese": "disease",
    "diseas": "disease",
    "yelow": "yellow",
    "pestiside": "pesticide",
    "fungus": "fungus",
    "fungal": "fungus",
    # Yield
    "yeild": "yield",
    "yeald": "yield",
    "prodution": "production",
    "harvst": "harvest",
    # Crop
    "tamatar": "tomato",
    "gehu": "wheat",
    "chawal": "rice",
    "dhan": "rice",
    "bhaat": "rice",
    "bhat": "rice",
    "makka": "maize",
    "ganna": "sugarcane",
    "aaloo": "potato",
    "alu": "potato",
}

OUT_OF_DOMAIN_PATTERNS = [
    r"\bmovie\b", r"\bfilm\b", r"\bcinema\b", r"\bcricket\b", r"\bfootball\b",
    r"\bsong\b", r"\bactor\b", r"\bactress\b", r"\bpresident\b", r"\bprime minister\b",
    r"\bpython\b", r"\bjavascript\b", r"\bcode\b", r"\bprogramming\b", r"\bsoftware\b",
    r"\bbirthday\b", r"\brecipe for cake\b", r"\bjoke\b", r"\bbitcoin\b", r"\bcrypto\b",
    r"\bshare market\b", r"\bstock price\b", r"\bfilm dekhni\b", r"\bmatch khelna\b",
]


# ─── 4. Advanced Phrase & Disambiguation Rules ────────────────────────────────

HIGH_PRIORITY_PHRASES: dict[str, list[str]] = {
    "fertilizer": [
        "which fertilizer", "what fertilizer", "use fertilizer", "apply fertilizer",
        "fertilizer should i use", "fertilizer for rice", "fertilizer for wheat",
        "low nitrogen", "soil has low nitrogen", "nitrogen is low", "nitrogen deficiency",
        "npk 19:19:19", "difference between npk", "urea vs npk", "urea vs",
        "dap fertilizer", "urea application", "potassium deficiency", "phosphorus deficiency",
        "zinc deficiency", "organic fertilizer", "vermicompost application", "biofertilizer",
        "apply potassium", "zinc fertilizer", "potassium and zinc", "dap and urea",
        "difference between fertilizer and soil improvement", "fertilizer vs soil improvement",
        "fertilizer or soil amendment", "fertilizer selection from soil improvement",
        "यूरिया खाद", "खाद कौन सी", "कौन सा उर्वरक", "नाइट्रोजन की कमी", "एनपीके 19:19:19",
        "यूरिया और एनपीके", "खाद कितनी", "डीएपी खाद", "जैविक खाद", "यूरिया कितना डालें",
        "खाद और मिट्टी सुधार में अंतर", "उर्वरक बनाम भूमि सुधार",
        "ಯಾವ ಗೊಬ್ಬರ", "ಯೂರಿಯಾ ಮತ್ತು ಎನ್‌ಪಿಕೆ", "ಸಾರಜನಕ ಕೊರತೆ", "ಗೊಬ್ಬರ ಪ್ರಮಾಣ", "ಡಿಎಪಿ ಗೊಬ್ಬರ",
        "ರಸಗೊಬ್ಬರ ಮತ್ತು ಮಣ್ಣು ಸುಧಾರಣೆ ವ್ಯತ್ಯಾಸ",
        "कोणते खत", "युरिया आणि एनपीके", "नायट्रोजनची कमतरता", "खताची मात्रा", "डीएपी खत",
        "खत आणि जमीन सुधारणा यातील फरक",
    ],
    "disease_detection": [
        "yellow leaves", "leaves turning yellow", "yellowing of leaves", "spots on leaves",
        "leaf spots", "brown spots", "white spots", "black spots", "leaf curl",
        "blight disease", "powdery mildew", "fungal infection", "pest attack",
        "caterpillar", "insects eating", "plant wilting", "stem borer", "plant dying",
        "tomato leaves", "leaves are turning", "why are my leaves", "leaves dry",
        "wilting and drying", "drying up rapidly", "wilting", "wilt", "concentric rings",
        "difference between disease and deficiency", "difference between plant disease and nutrient deficiency",
        "plant disease from nutrient deficiency", "disease vs deficiency", "disease or deficiency",
        "pest identification from pest prevention", "difference between pest identification and pest prevention",
        "pest identification vs pest prevention", "pest identification vs prevention",
        "seed treatment", "fir principle", "fir rule", "beej upchar", "seed dressing",
        "पत्तियां पीली", "पत्ती पीली", "पत्ते पीले", "पत्तियों पर धब्बे", "भूरे धब्बे",
        "कीट का हमला", "कीड़े लग गए", "पौधा सूख रहा", "पत्ती मुड़ रही", "ब्लाइट रोग", "गुलाबी सुंडी", "तना छेदक", "इल्ली लग गई",
        "रोग है या पोषक तत्व की कमी", "बीमारी या खाद की कमी", "कीट पहचान और कीट रोकथाम में अंतर",
        "बीज उपचार", "बीज संस्कार",
        "ಎಲೆಗಳು ಹಳದಿ", "ಹಳದಿ ಎಲೆ", "ಎಲೆಗಳಲ್ಲಿ ಕಲೆ", "ಕಪ್ಪು ಚುಕ್ಕೆ", "ಎಲೆ ಮುದುಡು", "ಕೀಟ ಬಾಧೆ",
        "ರೋಗವೋ ಪೋಷಕಾಂಶದ ಕೊರತೆಯೋ", "ಕೀಟ ಗುರುತಿಸುವಿಕೆ ಮತ್ತು ತಡೆಗಟ್ಟುವಿಕೆ ವ್ಯತ್ಯಾಸ", "ಬೀಜೋಪಚಾರ",
        "पाने पिवळी", "पिवळे पडणे", "पानांवर डाग", "पाने आकसणे", "बुरशी रोग", "कीड लागली", "बोंडअळीचा प्रादुर्भाव", "बोंडअळी",
        "रोग की अन्नद्रव्यांची कमतरता", "कीड ओळख आणि कीड प्रतिबंध फरक", "बियाणे प्रक्रिया",
    ],
    "soil": [
        "improve soil fertility", "soil fertility", "soil health", "soil test",
        "how can i improve soil", "how to improve soil", "soil ph", "acidic soil",
        "saline soil", "alkaline soil", "organic matter in soil", "green manure",
        "green manuring", "dhaincha", "sunhemp", "soil structure", "soil preparation",
        "heavy clay soil", "sandy soil improvement", "organic carbon in agricultural soil",
        "treat alkaline soil",
        "मिट्टी की उर्वरता", "मिट्टी की उपजाऊ", "मिट्टी का स्वास्थ्य", "मिट्टी की जांच",
        "मिट्टी का पीएच", "अम्लीय मिट्टी", "क्षारीय मिट्टी", "हरी खाद", "मृदा स्वास्थ्य",
        "ಮಣ್ಣಿನ ಫಲವತ್ತತೆ", "ಮಣ್ಣಿನ ಆರೋಗ್ಯ", "ಮಣ್ಣು ಪರೀಕ್ಷೆ", "ಮಣ್ಣು ಸುಧಾರಣೆ", "ಮಣ್ಣಿನ ಪಿಹೆಚ್",
        "मातीची सुपीकता", "जमिनीची सुपीकता", "माती परीक्षण", "मातीचा सामू", "जमीन सुधारणा",
    ],
    "irrigation": [
        "should i irrigate", "irrigate my crop today", "irrigate today", "when to water",
        "how much water", "irrigation schedule", "drip irrigation", "sprinkler irrigation",
        "watering interval", "water after rain", "soil moisture test", "need watering",
        "difference between irrigation scheduling and water conservation",
        "irrigation scheduling from water conservation", "irrigation scheduling vs water conservation",
        "drainage", "waterlogging", "water logged", "excess water in field",
        "पानी कब और कितना", "पानी कब", "पानी कितना", "पानी देना चाहिए",
        "do irrigation", "irrigation today", "water vegetables", "water during cri",
        "आज सिंचाई करें", "पानी कब दें", "सिंचाई का समय", "फसल को कितना पानी", "ड्रिप सिंचाई",
        "सिंचाई निर्धारण और जल संरक्षण में अंतर", "जलभराव", "पानी का निकास",
        "ನೀರಾವರಿ ಮಾಡಬೇಕೆ", "ಇಂದು ನೀರುಣಿಸಬೇಕೆ", "ಎಷ್ಟು ನೀರು", "ಹನಿ ನೀರಾವರಿ", "ನೀರು ಹಾಕಬೇಕೆ",
        "ನೀರಾವರಿ ವೇಳಾಪಟ್ಟಿ ಮತ್ತು ನೀರಿನ ಸಂರಕ್ಷಣೆ ವ್ಯತ್ಯಾಸ", "ಜಮೀನಿನಲ್ಲಿ ನೀರು ನಿಲ್ಲುವುದು",
        "आज पाणी द्यावे का", "सिंचनाची वेळ", "किती पाणी द्यावे", "ठिबक सिंचन", "पाणी सिंचन करावे का",
        "सिंचन वेळापत्रक आणि पाणी बचत यातील फरक", "शेतात पाणी साचणे", "पाण्याचा निचरा",
    ],
    "weather": [
        "weather today", "weather tomorrow", "rain forecast", "will it rain",
        "temperature forecast", "monsoon forecast", "humidity level", "weather in",
        "rain in", "temperature in", "heatwave warning", "frost protection", "heat stress",
        "आज का मौसम", "कल का मौसम", "बारिश का पूर्वानुमान", "तापमान कितना", "मौसम कैसा",
        "पाला पड़ना", "लू से बचाव",
        "ಇಂದಿನ ಹವಾಮಾನ", "ನಾಳೆಯ ಹವಾಮಾನ", "ಮಳೆ ಮುನ್ಸೂಚನೆ", "ತಾಪಮಾನ ಎಷ್ಟು", "ಬಿಸಿಗಾಳಿ",
        "आजचे हवामान", "उद्याचे हवामान", "पावसाचा अंदाज", "हवामान अंदाज", "थंडीची लाट",
    ],
    "yield": [
        "yield per hectare", "yield per acre", "expected yield", "crop yield",
        "wheat yield", "rice yield", "harvest output", "how much yield",
        "tonnes per hectare", "quintal per acre", "production per hectare",
        "average production", "average production of", "maximize maize crop yield",
        "factors govern cotton harvest output", "harvest output in",
        "harvest maturity from yield prediction", "difference between harvest maturity and yield prediction",
        "harvest maturity vs yield prediction", "maturity vs yield prediction",
        "प्रति हेक्टेयर गेहूं की औसत पैदावार", "प्रति हेक्टेयर उपज", "फसल की उपज",
        "गेहूं की उपज", "कुल पैदावार", "कितना उत्पादन", "कटाई की परिपक्वता और उपज अनुमान में अंतर",
        "ಪ್ರತಿ ಹೆಕ್ಟೇರ್ ಇಳುವರಿ", "ಬೆಳೆ ಉತ್ಪಾದನೆ", "ಗೋಧಿ ಇಳುವರಿ", "ಎಷ್ಟು ಇಳುವರಿ",
        "ಕೊಯ್ಲಿನ ಪಕ್ವತೆ ಮತ್ತು ಇಳುವರಿ ಮುನ್ಸೂಚನೆ ವ್ಯತ್ಯಾಸ",
        "प्रति हेक्टरी उत्पादन", "पिकाचे उत्पन्न", "गव्हाचे उत्पादन", "कापणी अंदाज",
        "कापणीची पक्वता आणि उत्पादन अंदाज फरक",
    ],
    "crop_recommendation": [
        "which crop to grow", "what crop to grow", "which crop should i sow", "best crop to",
        "crop for kharif", "crop for rabi", "crop for black soil", "suggest crop",
        "which crop", "what crop", "suitable crop",
        "difference between crop recommendation and crop rotation", "crop recommendation from crop rotation",
        "crop recommendation vs crop rotation", "crop recommendation vs rotation",
        "seed quality", "seed testing", "germination test", "seed germination", "seed storage",
        "sowing method", "planting depth", "plant spacing", "nursery management",
        "growth stage", "growth stages",
        "कौन सी फसल लगाएं", "क्या फसल लगाएं", "फसल सुझाव", "खरीफ की फसल", "रबी की फसल",
        "फसल अनुशंसा और फसल चक्र में अंतर", "बीज परीक्षण", "बीज अंकुरण", "बीज भंडारण",
        "बुवाई की विधि", "नर्सरी प्रबंधन",
        "ಯಾವ ಬೆಳೆ ಬೆಳೆಯಬೇಕು", "ಯಾವ ಬೆಳೆ ಹಾಕಲಿ", "ಬೆಳೆ ಆಯ್ಕೆ", "ಬೆಳೆ ಶಿಫಾರಸು",
        "ಬೆಳೆ ಶಿಫಾರಸು ಮತ್ತು ಬೆಳೆ ಪರಿವರ್ತನೆ ವ್ಯತ್ಯಾಸ", "ಬೀಜ ಪರೀಕ್ಷೆ", "ಬಿತ್ತನೆ ವಿಧಾನ",
        "कोणते पीक लावावे", "काय पेरावे", "पीक शिफारस", "योग्य पीक",
        "पीक शिफारस आणि पीक फेरपालट फरक", "बियाणे तपासणी", "बियाणे साठवणूक", "पेरणी पद्धत",
    ],
}


PUNCTUATION_CHARS = set("?!.,;:\"'()[]{}<>/\\|@#$%^&*~`_+=–—।॥")


def normalize_query_text(text: str) -> str:
    """Normalize text by lowering case, removing punctuation, and replacing common misspellings while preserving all Indic characters."""
    chars = [c if c not in PUNCTUATION_CHARS else " " for c in text.lower()]
    s = "".join(chars)
    tokens = s.split()
    normalized_tokens = [SPELLING_REPLACEMENTS.get(t, t) for t in tokens]
    return " ".join(normalized_tokens)


def is_out_of_domain(text_norm: str) -> bool:
    """Check if the question is unequivocally about non-agricultural topics."""
    for pattern in OUT_OF_DOMAIN_PATTERNS:
        if re.search(pattern, text_norm):
            # Check if there are any core agricultural keywords overriding it
            agri_overrides = ["crop", "soil", "fertilizer", "irrigation", "wheat", "rice", "tomato", "farm", "khet", "fasal"]
            if not any(w in text_norm for w in agri_overrides):
                return True
    return False


# ─── 5. Advanced Intent Detection with Disambiguation & Context ───────────────

def detect_intent(text: str, language: str = "en", history: list[dict] | None = None) -> str:
    """
    Intelligently detect the agricultural intent from text, supporting synonyms,
    misspellings, multi-token phrases, context history, and domain disambiguation.
    """
    text_norm = normalize_query_text(text)

    # Step 1: Check out-of-domain
    if is_out_of_domain(text_norm):
        return "default"

    # Step 1.5: High-priority concept & safety actions routing
    concept_action = detect_concept_action(text.lower())
    if concept_action == "CHEMICAL_INCOMPATIBILITY_ZINC_DAP":
        return "fertilizer"
    elif concept_action == "SPRAY_SAFETY_POLLINATORS_MIDDAY":
        return "disease_detection"
    elif concept_action in ("SEED_STORAGE", "SOWING_SPACING_NURSERY", "SEED_TESTING", "SEED_GERMINATION", "CROP_RECOMMENDATION_VS_ROTATION"):
        return "crop_recommendation"

    # High-priority Marathi/Regional tillering & fertilizer check:
    if ("भात" in text or "धान" in text or "rice" in text_norm) and ("फुटवे" in text or "tillering" in text_norm or "कल्ले" in text) and ("खत" in text or "खाद" in text or "fertilizer" in text_norm):
        return "fertilizer"

    # Step 2: High priority multi-token phrase scoring
    phrase_scores: dict[str, int] = {k: 0 for k in INTENT_KEYWORDS}
    for intent, phrases in HIGH_PRIORITY_PHRASES.items():
        for phrase in phrases:
            if phrase in text_norm or phrase in text.lower():
                phrase_scores[intent] += 6

    # Step 3: Disambiguation rules for overlapping terms
    # Rule A: Fertilizer with nutrient/soil mentions (e.g. "fertilizer for rice with low nitrogen", "potassium and zinc fertilizer")
    if ("fertilizer" in text_norm or "खाद" in text_norm or "उर्वरक" in text_norm or "खत" in text_norm or "ಗೊಬ್ಬರ" in text_norm) and (
        "nitrogen" in text_norm or "नाइट्रोजन" in text_norm or "soil" in text_norm or "मिट्टी" in text_norm or "deficiency" in text_norm
        or "potassium" in text_norm or "zinc" in text_norm or "dap" in text_norm or "urea" in text_norm or "apply" in text_norm
    ):
        phrase_scores["fertilizer"] += 12

    # Rule B: Soil improvement & green manure (e.g. "how can i improve soil fertility", "green manuring with dhaincha", "मिट्टी की उर्वरता और उपजाऊ शक्ति")
    if ("improve" in text_norm or "सुधार" in text_norm or "सुपीकता" in text_norm or "ಫಲವತ್ತತೆ" in text_norm or "green manure" in text_norm or "green manuring" in text_norm or "dhaincha" in text_norm or "sunhemp" in text_norm or "ph" in text_norm or "alkaline" in text_norm or "acidic" in text_norm or "उर्वरता" in text_norm or "उपजाऊ" in text_norm) and (
        "soil" in text_norm or "fertility" in text_norm or "मिट्टी" in text_norm or "माती" in text_norm or "ಮಣ್ಣು" in text_norm or "manuring" in text_norm or "manure" in text_norm or "dhaincha" in text_norm or "उपजाऊ" in text_norm or "उर्वरता" in text_norm
    ):
        phrase_scores["soil"] += 16

    # Rule C: Symptoms of disease / wilting / dying (e.g. "why are my tomato leaves turning yellow", "wilting and drying up")
    if ("yellow" in text_norm or "पील" in text_norm or "पिवळ" in text_norm or "ಹಳದಿ" in text_norm or "spot" in text_norm or "धब्ब" in text_norm or "कले" in text_norm or "wilt" in text_norm or "wilting" in text_norm or "drying up" in text_norm or "dying" in text_norm) and (
        "leaf" in text_norm or "leaves" in text_norm or "पत्त" in text_norm or "पान" in text_norm or "ಎಲೆ" in text_norm or "tomato" in text_norm or "टमाटर" in text_norm or "plant" in text_norm or "पौधा" in text_norm or "crop" in text_norm or "wheat" in text_norm or "गेहूं" in text_norm or "plants" in text_norm
    ):
        phrase_scores["disease_detection"] += 12

    # Rule D: Yield calculation / expectation (e.g. "how much wheat yield can i expect per hectare", "production of irrigated rice per acre", "मक्का की फसल का कुल उत्पादन")
    is_yield_term = ("yield" in text_norm or "पैदावार" in text_norm or "ಉತ್ಪಾದನ" in text_norm or "ಇಳುವರಿ" in text_norm or "उत्पादन" in text_norm or "production" in text_norm or "harvest output" in text_norm or ("उपज" in text_norm and "उपजाऊ" not in text_norm))
    if is_yield_term:
        if (
            "hectare" in text_norm or "acre" in text_norm or "ton" in text_norm or "quintal" in text_norm or "हेक्टेयर" in text_norm or "एकड़" in text_norm or "expect" in text_norm or "how much" in text_norm or "कितन" in text_norm or "ಎಷ್ಟು" in text_norm or "average" in text_norm or "per acre" in text_norm or "per hectare" in text_norm or "rice" in text_norm or "wheat" in text_norm or "maximize" in text_norm or "cotton" in text_norm or "मक्का" in text_norm or "कुल" in text_norm or "बढ़ाएं" in text_norm or "उत्पादन" in text_norm
        ):
            phrase_scores["yield"] += 14

    # Rule E: Irrigation decision & watering frequency (e.g. "should i irrigate my crop today", "should i do irigation today if rain is forecast", "पानी कब और कितना देना चाहिए")
    if ("irrigate" in text_norm or "watering" in text_norm or "सिंचाई" in text_norm or "सिचाई" in text_norm or "पाणी" in text_norm or "ನೀರು" in text_norm or "water" in text_norm) and (
        "today" in text_norm or "should i" in text_norm or "when" in text_norm or "आज" in text_norm or "कब" in text_norm or "ಇಂದು" in text_norm or "कितना" in text_norm or "forecast" in text_norm or "rain is" in text_norm or "vegetables" in text_norm or "cri" in text_norm or "water does wheat need" in text_norm or "पानी कब" in text_norm or "पानी कितना" in text_norm or "पानी देना" in text_norm
    ):
        phrase_scores["irrigation"] += 15

    # Rule F: Comparison of NPK and Urea
    if ("19:19:19" in text_norm or "npk" in text_norm) and ("urea" in text_norm or "यूरिया" in text_norm or "difference" in text_norm or "अंतर" in text_norm or "फरक" in text_norm or "ವ್ಯತ್ಯಾಸ" in text_norm):
        phrase_scores["fertilizer"] += 15

    # Step 4: Base keyword scoring (from INTENT_KEYWORDS)
    lang_key = language if language in SUPPORTED_LANGUAGES else "en"
    keyword_scores: dict[str, int] = {k: 0 for k in INTENT_KEYWORDS}
    for intent, lang_keywords in INTENT_KEYWORDS.items():
        for lang, keywords in lang_keywords.items():
            if lang == lang_key or lang == "en":
                weight = 2 if lang == lang_key else 1
                for kw in keywords:
                    if kw.lower() in text_norm:
                        keyword_scores[intent] += weight

    total_scores = {k: phrase_scores[k] + keyword_scores[k] for k in INTENT_KEYWORDS}
    best_intent = max(total_scores, key=lambda k: total_scores[k])

    if total_scores[best_intent] > 0:
        return best_intent

    # Step 5: Check conversation history context for follow-ups
    if history and len(history) > 0:
        ctx = extract_agricultural_context(text, history=history)
        if ctx.follow_up_type or len(text_norm.split()) <= 8:
            if "nitrogen" in text_norm or "phosphorus" in text_norm or "potassium" in text_norm or "नाइट्रोजन" in text_norm:
                return "fertilizer"
            if "water" in text_norm or "pani" in text_norm or "पानी" in text_norm or "moisture" in text_norm:
                return "irrigation"
            if "yield" in text_norm or "harvest" in text_norm or "production" in text_norm or "उपज" in text_norm:
                return "yield"
            if "disease" in text_norm or "spot" in text_norm or "yellow" in text_norm or "कीट" in text_norm:
                return "disease_detection"
            # Fall back to previous user intent if still in same train of thought
            for prev_turn in reversed(history):
                if prev_turn.get("role") in ("user", "farmer"):
                    prev_text = prev_turn.get("text", "")
                    prev_detected = detect_intent(prev_text, language)
                    if prev_detected != "default":
                        return prev_detected

    return "default"


# ─── 6. Substantive Agricultural Domain Response Generators ───────────────────

def get_rich_fertilizer_response(query_norm: str, language: str) -> str:
    """Generate detailed agronomic guidance for fertilizer inquiries."""
    is_nitrogen = "nitrogen" in query_norm or "नाइट्रोजन" in query_norm or "ಸಾರಜನಕ" in query_norm or "नायट्रोजन" in query_norm
    is_npk_urea_compare = ("19:19:19" in query_norm or "npk" in query_norm) and ("urea" in query_norm or "यूरिया" in query_norm or "difference" in query_norm or "अंतर" in query_norm)
    is_rice = "rice" in query_norm or "paddy" in query_norm or "धान" in query_norm or "चावल" in query_norm or "ಭತ್ತ" in query_norm or "भात" in query_norm

    if is_npk_urea_compare:
        if language == "hi":
            return (
                "### NPK 19:19:19 और यूरिया (Urea) में मुख्य अंतर:\n\n"
                "• **पोषक तत्व संरचना**:\n"
                "  - **यूरिया (Urea)**: इसमें केवल **46% नाइट्रोजन (N)** होता है। यह सिर्फ वानस्पतिक वृद्धि (पत्तियां और तना) बढ़ाता है।\n"
                "  - **NPK 19:19:19**: यह एक 100% जल-घुलनशील संतुलित उर्वरक है, जिसमें **19% नाइट्रोजन, 19% फॉस्फोरस ($P_2O_5$), और 19% पोटैशियम ($K_2O$)** समान अनुपात में होते हैं।\n\n"
                "• **प्रयोग का उद्देश्य और समय**:\n"
                "  - **यूरिया**: बुवाई के समय (बेसल) तथा कल्ले फूटते समय (टिलरिंग) मिट्टी में डाला जाता है।\n"
                "  - **NPK 19:19:19**: पौधे की प्रारंभिक अवस्था तथा फूल आने से पहले पर्णीय छिड़काव (Foliar Spray) या ड्रिप (Fertigation) के लिए उत्तम है। यह जड़, तने और फूल तीनों को एक साथ पोषण देता है।\n\n"
                "• **सुझाव**: किसी भी उर्वरक का प्रयोग हमेशा मिट्टी परीक्षण और फसल की वृद्धि अवस्था के अनुसार ही करें।"
            )
        elif language == "kn":
            return (
                "### NPK 19:19:19 ಮತ್ತು ಯೂರಿಯಾ ನಡುವಿನ ಪ್ರಮುಖ ವ್ಯತ್ಯಾಸಗಳು:\n\n"
                "• **ಪೋಷಕಾಂಶಗಳ ಸಂಯೋಜನೆ**:\n"
                "  - **ಯೂರಿಯಾ**: ಇದರಲ್ಲಿ ಕೇವಲ **46% ಸಾರಜನಕ (N)** ಇರುತ್ತದೆ. ಇದು ಕೇವಲ ಸಸ್ಯದ ಎಲೆ ಮತ್ತು ಕಾಂಡದ ಬೆಳವಣಿಗೆಗೆ ಸಹಕಾರಿ.\n"
                "  - **NPK 19:19:19**: ಇದು 100% ನೀರಿನಲ್ಲಿ ಕರಗುವ ಸಮತೋಲಿತ ಗೊಬ್ಬರವಾಗಿದ್ದು, ಸಮಾನ ಪ್ರಮಾಣದಲ್ಲಿ **19% ಸಾರಜನಕ, 19% ರಂಜಕ ಮತ್ತು 19% ಪೊಟ್ಯಾಸಿಯಮ್** ಹೊಂದಿರುತ್ತದೆ.\n\n"
                "• **ಬಳಕೆಯ ವಿಧಾನ**:\n"
                "  - **ಯೂರಿಯಾ**: ಬಿತ್ತನೆ ಸಮಯದಲ್ಲಿ ಮತ್ತು ಸಸಿ ಬೆಳೆಯುವ ಹಂತದಲ್ಲಿ ಮಣ್ಣಿಗೆ ನೀಡಲಾಗುತ್ತದೆ.\n"
                "  - **NPK 19:19:19**: ಎಲೆಗಳ ಮೇಲೆ ಸಿಂಪಡಿಸಲು (Foliar Spray) ಅಥವಾ ಹನಿ ನೀರಾವರಿ ಮೂಲಕ ನೀಡಲು ಅತ್ಯುತ್ತಮ.\n\n"
                "• **ಸಲಹೆ**: ಮಣ್ಣು ಪರೀಕ್ಷೆ ಮತ್ತು ಬೆಳೆಯ ಹಂತದ ಆಧಾರದ ಮೇಲೆ ಶಿಫಾರಸು ಮಾಡಿದ ಪ್ರಮಾಣದಲ್ಲಿ ಮಾತ್ರ ಗೊಬ್ಬರ ಬಳಸಿ."
            )
        elif language == "mr":
            return (
                "### NPK 19:19:19 आणि युरिया (Urea) मधील मुख्य फरक:\n\n"
                "• **घटकांचे प्रमाण**:\n"
                "  - **युरिया**: यामध्ये केवळ **46% नायट्रोजन (N)** असतो, जो झाडांच्या शाकीय वाढीसाठी उपयुक्त आहे.\n"
                "  - **NPK 19:19:19**: हे 100% पाण्यात विरघळणारे संतुलित खत असून यात **19% नायट्रोजन, 19% फॉस्फरस आणि 19% पोटॅश** समान प्रमाणात असतात.\n\n"
                "• **वापरण्याचा उद्देश आणि वेळ**:\n"
                "  - **युरिया**: पेरणीच्या वेळी व फुटवे फुटण्याच्या काळात जमिनीतून दिला जातो.\n"
                "  - **NPK 19:19:19**: झाडाच्या वाढीच्या सुरुवातीच्या टप्प्यात आणि फुले येण्यापूर्वी फवारणी किंवा ठिबकद्वारे देण्यासाठी सर्वोत्तम आहे.\n\n"
                "• **सल्ला**: खताचा वापर नेहमी माती परीक्षण व पिकाच्या गरजेनुसारच करावा."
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
                "• **Guidance**: Always calibrate exact fertilizer quantities according to your soil test report, crop growth stage, and local agricultural university recommendations."
            )

    if is_nitrogen:
        crop_name = "धान (Rice)" if is_rice else "आपकी फसल"
        crop_en = "rice" if is_rice else "your crop"
        if language == "hi":
            return (
                f"### {crop_name} में नाइट्रोजन की कमी और खाद प्रबंधन:\n\n"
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
        elif language == "kn":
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
        elif language == "mr":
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

    # General rich fertilizer guidance
    return RESPONSE_TEMPLATES["fertilizer"].get(language, RESPONSE_TEMPLATES["fertilizer"]["en"])


def get_rich_disease_response(query_norm: str, language: str) -> str:
    """Generate detailed pathology and diagnostic guidance for crop disease inquiries."""
    is_yellow = "yellow" in query_norm or "पील" in query_norm or "पिवळ" in query_norm or "ಹಳದಿ" in query_norm
    is_tomato = "tomato" in query_norm or "टमाटर" in query_norm or "ಟೊಮ್ಯಾಟೊ" in query_norm or "टोमॅटो" in query_norm

    if is_yellow:
        crop_display = "टमाटर (Tomato)" if is_tomato else "पौधे"
        crop_en = "tomato" if is_tomato else "crop"
        if language == "hi":
            return (
                f"### {crop_display} की पत्तियां पीली पड़ने के मुख्य कारण और समाधान:\n\n"
                "पत्तियों का पीला पड़ना (Chlorosis) कई अलग-अलग कारणों से हो सकता है। बिना पौधे की तस्वीर देखे पक्की बीमारी नहीं कही जा सकती, लेकिन ये 4 मुख्य कारण हैं:\n\n"
                "1. **पोषक तत्वों की कमी (Nutrient Deficiency)**:\n"
                "   - यदि केवल **निचली (पुरानी) पत्तियां** पीली हो रही हैं: यह मुख्य रूप से **नाइट्रोजन की कमी** है।\n"
                "   - यदि **ऊपरी (नई) पत्तियां** पीली हैं और नसें हरी हैं: यह **आयरन या जिंक की कमी** का संकेत है।\n\n"
                "2. **जलभराव या अधिक पानी (Over-watering)**:\n"
                "   - जड़ों में पानी जमा होने से जड़ें सांस नहीं ले पातीं और पत्तियां पीली होकर मुरझाने लगती हैं। जल निकासी सुधारें।\n\n"
                "3. **फफूंद या वायरल रोग (Blight / Virus)**:\n"
                "   - यदि पीली पत्तियों पर भूरे या काले छल्लेदार धब्बे हैं: यह **अगेती झुलसा (Early Blight)** हो सकता है।\n"
                "   - यदि पत्तियां मुड़कर पीली हो रही हैं: यह **लीफ कर्ल वायरस (Leaf Curl Virus)** हो सकता है जो सफेद मक्खी से फैलता है।\n\n"
                "4. **रस चूसक कीट (Sucking Pests)**:\n"
                "   - पत्तियों के नीचे सफेद मक्खी, एफिड्स या लाल मकड़ी (Mites) रस चूसते हैं जिससे पत्तियां पीली पड़ जाती हैं।\n\n"
                "• **अगला कदम**: सटीक पहचान के लिए कृपया प्रभावित पत्ती की साफ़ फोटो CropSense **Disease Detection** टूल में अपलोड करें।"
            )
        elif language == "kn":
            return (
                f"### {crop_en.capitalize()} ಎಲೆಗಳು ಹಳದಿಯಾಗಲು ಕಾರಣಗಳು ಮತ್ತು ಪರಿಹಾರ:\n\n"
                "ಎಲೆಗಳು ಹಳದಿಯಾಗಲು (ಕ್ಲೋರೋಸಿಸ್) ಅನೇಕ ಸಂಭಾವ್ಯ ಕಾರಣಗಳಿವೆ:\n\n"
                "1. **ಪೋಷಕಾಂಶಗಳ ಕೊರತೆ**:\n"
                "   - ಕೆಳಗಿನ ಹಳೆಯ ಎಲೆಗಳು ಹಳದಿಯಾದರೆ: **ಸಾರಜನಕ ಕೊರತೆ**.\n"
                "   - ಮೇಲಿನ ಹೊಸ ಎಲೆಗಳು ಹಳದಿಯಾದರೆ: **ಕಬ್ಬಿಣ ಅಥವಾ ಸತುವಿನ ಕೊರತೆ**.\n"
                "2. **ಹೆಚ್ಚುವರಿ ನೀರು ಅಥವಾ ತೇವಾಂಶ**: ಬೇರುಗಳಿಗೆ ಗಾಳಿ ಸಿಗದೆ ಎಲೆಗಳು ಹಳದಿಯಾಗುತ್ತವೆ.\n"
                "3. **ಶಿಲೀಂಧ್ರ ಅಥವಾ ವೈರಸ್ ರೋಗ**: ಚುಕ್ಕೆಗಳಿದ್ದರೆ ಬ್ಲೈಟ್ ರೋಗ, ಎಲೆ ಮುದುಡಿದ್ದರೆ ವೈರಸ್ ರೋಗ.\n"
                "4. **ರಸಹೀರುವ ಕೀಟಗಳು**: ಎಲೆಗಳ ಅಡಿಯಲ್ಲಿ ಬಿಳಿ ನೊಣ ಅಥವಾ ಪರೋಪಜೀವಿ ಕೀಟಗಳ ಉಪಟಳ.\n\n"
                "• **ಸಲಹೆ**: ರೋಗವನ್ನು ಖಚಿತಪಡಿಸಲು ಬಾಧಿತ ಎಲೆಯ ಸ್ಪಷ್ಟ ಫೋಟೋವನ್ನು CropSense **Disease Detection** ಉಪಕರಣಕ್ಕೆ ಅಪ್‌ಲೋಡ್ ಮಾಡಿ."
            )
        elif language == "mr":
            return (
                f"### {crop_en.capitalize()} पिकाची पाने पिवळी पडण्याची कारणे व उपाय:\n\n"
                "पाने पिवळी पडण्याची (क्लोरोसिस) मुख्य कारणे खालीलप्रमाणे आहेत:\n\n"
                "1. **अन्नद्रव्यांची कमतरता**:\n"
                "   - खालची जुनी पाने पिवळी असल्यास: **नायट्रोजनची कमतरता**.\n"
                "   - वरची नवीन पाने पिवळी असल्यास: **लोह (Iron) किंवा झिंकची कमतरता**.\n"
                "2. **जास्त पाणी किंवा पाण्याचा निचरा न होणे**: मुळांना प्राणवायू न मिळाल्याने पाने पिवळी होतात.\n"
                "3. **बुरशीजन्य रोग किंवा करपा**: पानांवर तपकिरी/काळे डाग असल्यास करपा (Blight) असू शकतो.\n"
                "4. **रसशोषक किडी**: पांढरी माशी किंवा मावा पानांमधील रस शोषून घेतात.\n\n"
                "• **पुढील पायरी**: अचूक रोगाच्या निदानासाठी पानांचा स्पष्ट फोटो CropSense **Disease Detection** साधनावर अपलोड करा."
            )
        else:
            return (
                f"### Causes and Solutions for Yellow Leaves on {crop_en.capitalize()}:\n\n"
                "Yellowing leaves (chlorosis) can stem from multiple distinct issues. Without an image, a conclusive diagnosis cannot be made, but consider these primary causes:\n\n"
                "1. **Nutrient Imbalance**:\n"
                "   - **Nitrogen Deficiency**: Older/lower leaves turn uniformly pale yellow first.\n"
                "   - **Iron or Zinc Deficiency**: Younger/upper leaves show interveinal yellowing (veins stay green).\n\n"
                "2. **Watering Issues & Poor Drainage**:\n"
                "   - Over-saturated root zones choke oxygen uptake, leading to limp, yellowing foliage.\n\n"
                "3. **Fungal Blight or Viral Infection**:\n"
                "   - Brown concentric spots alongside yellow margins suggest **Early Blight** (*Alternaria*).\n"
                "   - Stunted, curled, yellowing leaves often indicate **Yellow Leaf Curl Virus**, transmitted by whiteflies.\n\n"
                "4. **Sap-Sucking Pests**:\n"
                "   - Inspect leaf undersides for aphids, whiteflies, or spider mites extracting plant juices.\n\n"
                "• **Recommended Action**: Upload a clear photograph of the symptomatic leaf to the CropSense **Disease Detection** tool for an instant visual ML classification."
            )

    return RESPONSE_TEMPLATES["disease_detection"].get(language, RESPONSE_TEMPLATES["disease_detection"]["en"])


def get_rich_soil_response(query_norm: str, language: str) -> str:
    """Generate detailed guidance for soil health and fertility improvement."""
    if language == "hi":
        return (
            "### मिट्टी की उर्वरता और स्वास्थ्य सुधारने के 5 वैज्ञानिक तरीके:\n\n"
            "1. **नियमित मिट्टी परीक्षण (Soil Testing)**:\n"
            "   - हर 2–3 साल में मिट्टी की जांच करवाएं। इससे मिट्टी का pH, जैविक कार्बन और N-P-K का स्तर पता चलता है।\n\n"
            "2. **जैविक पदार्थ बढ़ाएं (Organic Matter)**:\n"
            "   - प्रति हेक्टेयर 8–10 टन अच्छी सड़ी गोबर की खाद (FYM) या 2–3 टन वर्मीकम्पोस्ट (केंचुआ खाद) बुवाई से पहले मिलाएं।\n\n"
            "3. **हरी खाद का प्रयोग (Green Manuring)**:\n"
            "   - वर्षा ऋतु से पहले ढैंचा (Dhaincha) या सनई (Sunhemp) बोएं और 45–50 दिन बाद मिट्टी में पलट दें। इससे मिट्टी में 20–25 किग्रा प्राकृतिक नाइट्रोजन जुड़ती है।\n\n"
            "4. **फसल चक्र अपनाएं (Crop Rotation)**:\n"
            "   - दलहनी फसलों (मूंग, उड़द, चना) को अनाज वाली फसलों के बाद लगाएं। दलहन की जड़ें हवा से नाइट्रोजन खींचकर मिट्टी को समृद्ध करती हैं।\n\n"
            "5. **जैव उर्वरक (Biofertilizers)**:\n"
            "   - राइजोबियम, एजोटोबैक्टर और पीएसबी (PSB) का प्रयोग करें, जो मिट्टी में जमे फॉस्फोरस को घोलकर पौधों तक पहुंचाते हैं।"
        )
    elif language == "kn":
        return (
            "### ಮಣ್ಣಿನ ಫಲವತ್ತತೆ ಮತ್ತು ಆರೋಗ್ಯವನ್ನು ಸುಧಾರಿಸುವ ಪ್ರಮುಖ ವಿಧಾನಗಳು:\n\n"
            "1. **ಮಣ್ಣು ಪರೀಕ್ಷೆ**: ಪ್ರತಿ 2-3 ವರ್ಷಗಳಿಗೊಮ್ಮೆ ಮಣ್ಣು ಪರೀಕ್ಷೆ ನಡೆಸಿ ಮಣ್ಣಿನ ಪಿಹೆಚ್ ಮತ್ತು ಪೋಷಕಾಂಶಗಳ ಮಟ್ಟವನ್ನು ತಿಳಿಯಿರಿ.\n"
            "2. **ಸಾವಯವ ಗೊಬ್ಬರ ಬಳಕೆ**: ಹೆಕ್ಟೇರ್‌ಗೆ 8-10 ಟನ್ ಕೊಟ್ಟಿಗೆ ಗೊಬ್ಬರ ಅಥವಾ 2-3 ಟನ್ ಎರೆಹುಳು ಗೊಬ್ಬರವನ್ನು ಮಣ್ಣಿಗೆ ಸೇರಿಸಿ.\n"
            "3. **ಹಸಿರೆಲೆ ಗೊಬ್ಬರ**: ಸೆಣಬು ಅಥವಾ ಡೈಂಚಾ ಬೆಳೆದು 45 ದಿನಗಳಲ್ಲಿ ಮಣ್ಣಿನಲ್ಲಿ ಕರಗಿಸಿ, ಇದು ನೈಸರ್ಗಿಕ ಸಾರಜನಕವನ್ನು ಹೆಚ್ಚಿಸುತ್ತದೆ.\n"
            "4. **ಬೆಳೆ ಪರಿವರ್ತನೆ**: ಧಾನ್ಯ ಬೆಳೆಗಳ ನಂತರ ದ್ವಿದಳ ಧಾನ್ಯಗಳನ್ನು (ಕಾಳುಗಳು) ಬೆಳೆಯುವುದರಿಂದ ಮಣ್ಣಿನ ಫಲವತ್ತತೆ ವೃದ್ಧಿಯಾಗುತ್ತದೆ.\n"
            "5. **ಜೈವಿಕ ಗೊಬ್ಬರಗಳು**: ರೈಜೋಬಿಯಂ ಮತ್ತು ಪಿಎಸ್‌ಬಿ ಜೈವಿಕ ಗೊಬ್ಬರಗಳನ್ನು ಬಳಸಿ."
        )
    elif language == "mr":
        return (
            "### जमिनीची सुपीकता सुधारण्यासाठी ५ महत्त्वाचे उपाय:\n\n"
            "1. **नियमित माती परीक्षण**: दर २-३ वर्षांनी माती परीक्षण करून जमिनीचा सामू (pH), सेंद्रिय कर्ब आणि अन्नद्रव्ये तपासा.\n"
            "2. **सेंद्रिय खतांचा वापर**: हेक्टरी ८ ते १० टन चांगले कुजलेले शेणखत किंवा २-३ टन गांडूळ खत जमिनीत मिसळा.\n"
            "3. **हिरवळीची खते**: ताग किंवा धैंचा पेरून ४५ दिवसांनी जमिनीत गाडा. यामुळे नत्र आणि सेंद्रिय कर्ब मोठ्या प्रमाणात वाढतो.\n"
            "4. **पिकांची फेरपालट**: तृणधान्य पिकांनंतर कडधान्य (मूग, उडीद, हरभरा) पिकांची लागवड करा.\n"
            "5. **जिवाणू खते (Biofertilizers)**: रायझोबियम, ॲझोटोबॅक्टर आणि पीएसबीचा वापर करून जमिनीतील अन्नद्रव्यांची उपलब्धता वाढवा."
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
            "   - Treat seeds or soil with Rhizobium (for pulses), Azotobacter/Azospirillum (for cereals), and Phosphate Solubilizing Bacteria (PSB) to mobilize fixed phosphorus."
        )


def get_rich_irrigation_response(query_norm: str, language: str) -> str:
    """Generate detailed guidance for irrigation decision-making."""
    if language == "hi":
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
            "• **सटीक सलाह**: अपने खेत की मिट्टी की नमी व मौसम के आधार पर CropSense **Smart Irrigation** टूल का प्रयोग करें।"
        )
    elif language == "kn":
        return (
            "### ಇಂದು ಬೆಳೆಗೆ ನೀರಾವರಿ ಮಾಡಬೇಕೆ ಎಂದು ನಿರ್ಧರಿಸುವುದು ಹೇಗೆ?\n\n"
            "1. **ಹವಾಮಾನ ಮುನ್ಸೂಚನೆ ಪರಿಶೀಲಿಸಿ**: ಮುಂದಿನ 24–48 ಗಂಟೆಗಳಲ್ಲಿ ಮಳೆಯ ಮುನ್ಸೂಚನೆ ಇದ್ದರೆ ನೀರಾವರಿ ಮಾಡಬೇಡಿ.\n"
            "2. **ಮಣ್ಣಿನ ತೇವಾಂಶ ಪರೀಕ್ಷೆ**: 10-15 ಸೆಂ.ಮೀ ಆಳದ ಮಣ್ಣನ್ನು ಕೈಯಲ್ಲಿ ಉಂಡೆ ಕಟ್ಟಿ ನೋಡಿ, ಉಂಡೆಯಾದರೆ ತೇವಾಂಶವಿದೆ ಎಂದರ್ಥ.\n"
            "3. **ಬೆಳೆಯ ಹಂತ**: ಹೂವಾಡುವ ಹಂತ ಮತ್ತು ಕಾಳು ಕಟ್ಟುವ ಹಂತಗಳಲ್ಲಿ ನೀರಿನ ಕೊರತೆಯಾಗದಂತೆ ನೋಡಿಕೊಳ್ಳಿ.\n"
            "4. **ಸಮಯ**: ಮುಂಜಾನೆ ಅಥವಾ ಸಂಜೆಯ ಸಮಯದಲ್ಲಿ ನೀರು ಹಾಯಿಸುವುದು ಉತ್ತಮ.\n\n"
            "• **ಸಲಹೆ**: ಲೈವ್ ಹವಾಮಾನ ಮತ್ತು ತೇವಾಂಶ ಆಧಾರಿತ ಲೆಕ್ಕಾಚಾರಕ್ಕಾಗಿ CropSense **Smart Irrigation** ಸಾಧನ ಬಳಸಿ."
        )
    elif language == "mr":
        return (
            "### आज शेताला पाणी द्यावे की नाही हे कसे ठरवाल?\n\n"
            "1. **हवामानाचा अंदाज तपासा**: पुढील २४ ते ४८ तासांत पावसाची शक्यता असल्यास पाणी देणे टाळा.\n"
            "2. **जमिनीतील ओलावा तपासा**: जमिनीतून १०-१५ सेंमी खोलीवरील माती हातात घेऊन लाडू बांधून पहा. मातीचा लाडू सहज तुटत नसेल तर पाणी देण्याची गरज नाही.\n"
            "3. **पिकाची संवेदनशील अवस्था**: फुलोरा व दाणे भरण्याच्या काळात पिकाला पाण्याची सर्वाधिक गरज असते.\n"
            "4. **वेळ**: पाणी नेहमी सकाळी किंवा संध्याकाळी द्यावे, जेणेकरून बाष्पीभवन कमी होईल.\n\n"
            "• **सल्ला**: अचूक सल्ल्यासाठी CropSense **Smart Irrigation** साधनाची मदत घ्या."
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
            "• **Automated Advice**: Use the CropSense **Smart Irrigation** module to compute an automated recommendation based on local live weather and crop growth stage."
        )


def get_rich_yield_response(query_norm: str, language: str) -> str:
    """Generate realistic crop yield benchmarks and explanation of factors."""
    is_wheat = "wheat" in query_norm or "गेहूं" in query_norm or "ಗೋಧಿ" in query_norm or "गहू" in query_norm
    is_rice = "rice" in query_norm or "paddy" in query_norm or "धान" in query_norm or "ಭತ್ತ" in query_norm or "भात" in query_norm

    crop_name = "गेहूं (Wheat)" if is_wheat else ("धान (Rice)" if is_rice else "फसल")
    crop_en = "wheat" if is_wheat else ("rice" if is_rice else "major crops")

    if language == "hi":
        return (
            f"### {crop_name} की अनुमानित पैदावार और मुख्य कारक:\n\n"
            f"• **औसत उपज बेंचमार्क**:\n"
            f"  - सिंचित **गेहूं**: सामान्यतः **3.5 से 5.5 टन प्रति हेक्टेयर** (लगभग 14 से 22 क्विंटल प्रति एकड़)।\n"
            f"  - सिंचित **धान**: सामान्यतः **3.5 से 6.5 टन प्रति हेक्टेयर** (लगभग 14 से 26 क्विंटल प्रति एकड़)।\n\n"
            "• **उपज को प्रभावित करने वाले 5 मुख्य कारक**:\n"
            "  1. **प्रमाणित उन्नत बीज**: अच्छी रोगरोधी संकर या अधिक उपज वाली किस्म का चयन।\n"
            "  2. **सटीक बुवाई समय**: समय पर बुवाई (गेहूं में 15–25 नवंबर)। देर से बुवाई पर उपज 30–40 किग्रा/दिन घट जाती है।\n"
            "  3. **संतुलित पोषण (N-P-K व जिंक)**: केवल यूरिया पर निर्भर न रहें; फॉस्फोरस, पोटाश और जिंक भी दें।\n"
            "  4. **महत्वपूर्ण अवस्थाओं पर सिंचाई**: ताज जड़ निकलने और दाना भरते समय पानी की कमी न होने दें।\n"
            "  5. **समय पर खरपतवार नियंत्रण**: बुवाई के 20–35 दिनों के भीतर निराई-गुड़ाई अवश्य करें।\n\n"
            "• **CropSense AI Yield Prediction**: अपने विशिष्ट राज्य, ज़िले, फसल और मौसम के ऐतिहासिक डेटा आधारित मॉडल से सटीक उपज अनुमान के लिए साइडबार में **Yield Prediction** टूल का प्रयोग करें।"
        )
    elif language == "kn":
        return (
            f"### {crop_en.capitalize()} ಬೆಳೆ ಇಳುವರಿ ಮತ್ತು ಪ್ರಮುಖ ಅಂಶಗಳು:\n\n"
            "• **ಸರಾಸರಿ ಇಳುವರಿ**:\n"
            "  - ನೀರಾವರಿ ಗೋಧಿ: ಹೆಕ್ಟೇರ್‌ಗೆ **3.5 ರಿಂದ 5.5 ಟನ್**.\n"
            "  - ನೀರಾವರಿ ಭತ್ತ: ಹೆಕ್ಟೇರ್‌ಗೆ **3.5 ರಿಂದ 6.5 ಟನ್**.\n\n"
            "• **ಇಳುವರಿ ಹೆಚ್ಚಿಸುವ ಪ್ರಮುಖ ಅಂಶಗಳು**:\n"
            "  1. ಗುಣಮಟ್ಟದ ಸುಧಾರಿತ ತಳಿಗಳ ಆಯ್ಕೆ.\n"
            "  2. ಸೂಕ್ತ ಸಮಯದಲ್ಲಿ ಬಿತ್ತನೆ.\n"
            "  3. ಸಮತೋಲಿತ ಪೋಷಕಾಂಶ ನಿರ್ವಹಣೆ (NPK ಮತ್ತು ಸತು).\n"
            "  4. ನಿರ್ಣಾಯಕ ಹಂತಗಳಲ್ಲಿ ಸಮಯೋಚಿತ ನೀರಾವರಿ.\n"
            "  5. ಕಳೆ ಮತ್ತು ಕೀಟ ನಿರ್ವಹಣೆ.\n\n"
            "• **ಸಲಹೆ**: ನಿಮ್ಮ ರಾಜ್ಯ, ಜಿಲ್ಲೆ ಮತ್ತು ಋತುಮಾನದ ಆಧಾರದ ಮೇಲೆ ನಿಖರ ಇಳುವರಿ ಅಂದಾಜಿಗೆ CropSense **Yield Prediction** ಸಾಧನ ಬಳಸಿ."
        )
    elif language == "mr":
        return (
            f"### {crop_en.capitalize()} पिकाचे अपेक्षित उत्पादन व महत्त्वाचे घटक:\n\n"
            "• **सरासरी उत्पादन अंदाज**:\n"
            "  - बागायती गहू: हेक्टरी **३.५ ते ५.५ टन** (एकरला १४ ते २२ क्विंटल).\n"
            "  - बागायती भात: हेक्टरी **३.५ ते ६.५ टन** (एकरला १४ ते २६ क्विंटल).\n\n"
            "• **उत्पादन वाढवणारे ५ मुख्य घटक**:\n"
            "  1. सुधारित व प्रमाणित बियाणांचा वापर.\n"
            "  2. वेळेवर पेरणी.\n"
            "  3. संतुलित खत व्यवस्थापन (नत्र, स्फुरद, पालाश आणि सूक्ष्म अन्नद्रव्ये).\n"
            "  4. संवेदनशील अवस्थेत पाणी व्यवस्थापन.\n"
            "  5. वेळेवर तण नियंत्रण.\n\n"
            "• **CropSense AI Yield Prediction**: आपल्या राज्य, जिल्हा आणि हंगामाच्या आधारावर अचूक अंदाजासाठी **Yield Prediction** साधन वापरा."
        )
    else:
        return (
            f"### Expected Yield Benchmarks & Yield-Determining Factors for {crop_en.capitalize()}:\n\n"
            "• **Realistic Yield Benchmarks (under good management)**:\n"
            "  - **Irrigated Wheat**: **3.5 to 5.5 tonnes/ha** (approx. 14–22 quintals/acre).\n"
            "  - **Irrigated Rice**: **3.5 to 6.5 tonnes/ha** (approx. 14–26 quintals/acre).\n"
            "  - **Maize (Corn)**: **4.0 to 7.0 tonnes/ha**.\n\n"
            "• **Top 5 Factors Governing Actual Realized Yield**:\n"
            "  1. **High-Yielding & Certified Seed**: Disease-resistant varieties suited to local agro-climatic conditions.\n"
            "  2. **Optimum Sowing Window**: Late sowing in wheat reduces grain-filling duration and decreases yields by 1–1.5% per day of delay.\n"
            "  3. **Balanced Plant Nutrition**: Balanced N-P-K plus secondary and micronutrients (especially Zinc and Sulfur).\n"
            "  4. **Timely Critical-Stage Irrigation**: Moisture availability during root initiation, tillering, and grain-filling.\n"
            "  5. **Early Weed Management**: Keeping fields weed-free within the first 25–40 days after emergence.\n\n"
            "• **CropSense ML Yield Prediction**: For a fine-grained, localized prediction based on state, district, crop, and season, use the **Yield Prediction** tool in the sidebar."
        )


def get_rich_crop_response(query_norm: str, language: str) -> str:
    """Generate agronomic crop choice guidance based on seasons and soil."""
    if language == "hi":
        return (
            "### अपनी जमीन और मौसम के अनुसार सही फसल का चयन:\n\n"
            "• **मौसम अनुसार उपयुक्त फसलें**:\n"
            "  - **खरीफ (मानसून - जून से अक्टूबर)**: धान, मक्का, कपास, सोयाबीन, मूंगफली, अरहर, बाजरा।\n"
            "  - **रबी (सर्दियों - अक्टूबर से मार्च)**: गेहूं, सरसों, चना, जौ, मसूर, मटर, आलू।\n"
            "  - **जायद (गर्मी - मार्च से जून)**: तरबूज, खरबूजा, खीरा, ककड़ी, भिंडी, मूंग, चारा फसलें।\n\n"
            "• **मिट्टी अनुसार चयन**:\n"
            "  - **काली मिट्टी (Black Soil)**: कपास, सोयाबीन, चना, गेहूं के लिए सबसे उपयुक्त।\n"
            "  - **जलोढ़ मिट्टी (Alluvial Soil)**: धान, गेहूं, गन्ना, मक्का और सब्जियों के लिए उत्तम।\n"
            "  - **लाल मिट्टी (Red Soil)**: मूंगफली, मोटे अनाज (बाजरा, रागी) और दालें।\n\n"
            "• **डेटा-आधारित अनुशंसा**: अपने ज़िले की मिट्टी (N-P-K), तापमान और वर्षा के आधार पर मशीन लर्निंग मॉडल से सुझाव पाने के लिए **Crop Recommendation** टूल पर जाएँ।"
        )
    elif language == "kn":
        return (
            "### ಋತುಮಾನ ಮತ್ತು ಮಣ್ಣಿಗೆ ಸೂಕ್ತವಾದ ಬೆಳೆಗಳ ಆಯ್ಕೆ:\n\n"
            "• **ಋತುಮಾನ ಆಧಾರಿತ ಬೆಳೆಗಳು**:\n"
            "  - **ಖಾರಿಫ್ (ಮುಂಗಾರು)**: ಭತ್ತ, ಜೋಳ, ರಾಗಿ, ಹತ್ತಿ, ಸೋಯಾಬೀನ್, ಕಡಲೆಕಾಯಿ.\n"
            "  - **ರಬಿ (ಹಿಂಗಾರು)**: ಗೋಧಿ, ಕಡಲೆ, ಸಾಸಿವೆ, ಜೋಳ, ಸೂರ್ಯಕಾಂತಿ.\n"
            "  - **ಜೈದ್ (ಬೇಸಿಗೆ)**: ಕಲ್ಲಂಗಡಿ, ಸೌತೆಕಾಯಿ, ಹೆಸರುಕಾಲು, ತರಕಾರಿಗಳು.\n\n"
            "• **ಸಲಹೆ**: ನಿಮ್ಮ ಮಣ್ಣಿನ ಪೋಷಕಾಂಶಗಳು ಮತ್ತು ಹವಾಮಾನ ಡೇಟಾ ಆಧಾರಿತ ನಿಖರ ಶಿಫಾರಸಿಗಾಗಿ CropSense **Crop Recommendation** ಸಾಧನ ಬಳಸಿ."
        )
    elif language == "mr":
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


async def get_rich_weather_response(query_raw: str, language: str) -> str:
    """Generate live weather or forecast guidance, including Open-Meteo live lookup when location is mentioned."""
    query_lower = query_raw.lower()
    
    # Common Indian agricultural hubs / cities to inspect
    location_names = [
        "pune", "mumbai", "delhi", "bengaluru", "bangalore", "nagpur", "nashik",
        "jaipur", "lucknow", "hyderabad", "chennai", "kolkata", "patna", "indore",
        "bhopal", "ahmedabad", "surat", "ludhiana", "amritsar", "mysore", "mysuru",
        "hubballi", "dharwad", "belagavi", "solapur", "kolhapur", "satara", "aurangabad",
        "पुणे", "मुंबई", "दिल्ली", "नागपुर", "नासिक", "बेंगलुरु", "बेंगलोर", "जयपुर",
        "लखनऊ", "हैदराबाद", "कोलकाता", "पटना", "इंदौर", "भोपाल", "ಬೆಂಗಳೂರು", "ಮೈಸೂರು",
    ]

    matched_loc = None
    for loc in location_names:
        if loc in query_lower:
            matched_loc = loc
            break

    if matched_loc:
        try:
            from app.services.live_weather_service import geocode_location, get_current_weather
            geo = await geocode_location(matched_loc)
            if geo and "latitude" in geo and "longitude" in geo:
                weather = await get_current_weather(geo["latitude"], geo["longitude"])
                display_name = geo.get("display_name", matched_loc.capitalize())
                temp = weather.get("temperature", "N/A")
                cond = weather.get("condition", "N/A")
                emoji = weather.get("emoji", "🌤️")
                hum = weather.get("humidity", "N/A")
                wind = weather.get("wind_speed", "N/A")
                precip = weather.get("precipitation", "0.0")

                if language == "hi":
                    return (
                        f"### {display_name} का लाइव मौसम:\n\n"
                        f"• **तापमान**: **{temp}°C**\n"
                        f"• **मौसम स्थिति**: **{cond} {emoji}**\n"
                        f"• **आर्द्रता (Humidity)**: **{hum}%**\n"
                        f"• **हवा की गति**: **{wind} km/h**\n"
                        f"• **वर्षा (Precipitation)**: **{precip} mm**\n\n"
                        "• **कृषि सलाह**: यदि बारिश 0 मिमी है और हवा की गति सामान्य है, तो कीटनाशक या पर्णीय स्प्रे किया जा सकता है। विस्तृत 7-दिवसीय पूर्वानुमान के लिए **Weather** पेज देखें।"
                    )
                elif language == "kn":
                    return (
                        f"### {display_name} ಲೈವ್ ಹವಾಮಾನ ವರದಿ:\n\n"
                        f"• **ತಾಪಮಾನ**: **{temp}°C**\n"
                        f"• **ಹವಾಮಾನ ಸ್ಥಿತಿ**: **{cond} {emoji}**\n"
                        f"• **ಆರ್ದ್ರತೆ**: **{hum}%**\n"
                        f"• **ಗಾಳಿ ವೇಗ**: **{wind} km/h**\n"
                        f"• **ಮಳೆ**: **{precip} mm**\n\n"
                        "• **ಕೃಷಿ ಸಲಹೆ**: 7 ದಿನಗಳ ವಿವರವಾದ ಮುನ್ಸೂಚನೆಗಾಗಿ CropSense **Weather** ಪುಟ ನೋಡಿ."
                    )
                elif language == "mr":
                    return (
                        f"### {display_name} चे थेट हवामान:\n\n"
                        f"• **तापमान**: **{temp}°C**\n"
                        f"• **हवामान स्थिती**: **{cond} {emoji}**\n"
                        f"• **आर्द्रता**: **{hum}%**\n"
                        f"• **वाऱ्याचा वेग**: **{wind} km/h**\n"
                        f"• **पाऊस**: **{precip} mm**\n\n"
                        "• **कृषी सल्ला**: सविस्तर ७ दिवसांच्या हवामान अंदाजासाठी **Weather** पेज पहा."
                    )
                else:
                    return (
                        f"### Live Weather for {display_name}:\n\n"
                        f"• **Temperature**: **{temp}°C**\n"
                        f"• **Condition**: **{cond} {emoji}**\n"
                        f"• **Relative Humidity**: **{hum}%**\n"
                        f"• **Wind Speed**: **{wind} km/h**\n"
                        f"• **Precipitation**: **{precip} mm**\n\n"
                        "• **Agronomic Advisory**: Suitable for routine field scouting. Avoid foliar chemical sprays if rain or high wind (>15 km/h) is imminent. Check the **Weather** page for an hourly 7-day forecast."
                    )
        except Exception as exc:
            logger.warning("Could not fetch live weather for %s: %s", matched_loc, exc)

    # General weather response
    return RESPONSE_TEMPLATES["weather"].get(language, RESPONSE_TEMPLATES["weather"]["en"])


def get_rich_fallback_response(language: str) -> str:
    """Polite, informative fallback for unsupported or ambiguous questions."""
    if language == "hi":
        return (
            "मैं **CropSense AI**, आपका समर्पित कृषि सहायक हूँ। मैं विशेष रूप से खेती और किसानी से संबंधित प्रश्नों में मदद करता हूँ।\n\n"
            "आप मुझसे निम्नलिखित विषयों पर पूछ सकते हैं:\n"
            "• **फसल अनुशंसा** – जैसे: 'काली मिट्टी में कौन सी फसल लगाएं?'\n"
            "• **रोग पहचान व उपचार** – जैसे: 'टमाटर की पत्तियां पीली क्यों हो रही हैं?'\n"
            "• **उर्वरक सलाह** – जैसे: 'NPK 19:19:19 और यूरिया में क्या अंतर है?'\n"
            "• **सिंचाई प्रबंधन** – जैसे: 'क्या आज खेत में पानी देना चाहिए?'\n"
            "• **मिट्टी का स्वास्थ्य** – जैसे: 'मिट्टी की उर्वरता कैसे सुधारें?'\n"
            "• **उपज का अनुमान** – जैसे: 'प्रति हेक्टेयर गेहूं की पैदावार कितनी होगी?'\n"
            "• **मौसम जानकारी** – जैसे: 'पुणे में मौसम और बारिश कैसी रहेगी?'\n\n"
            "कृपया अपना प्रश्न खेती से संबंधित शब्दों में पूछें!"
        )
    elif language == "kn":
        return (
            "ನಾನು **CropSense AI**, ನಿಮ್ಮ ಕೃಷಿ ಸಹಾಯಕ. ನಾನು ಕೃಷಿ ಮತ್ತು ಬೆಳೆಗಳಿಗೆ ಸಂಬಂಧಿಸಿದ ಪ್ರಶ್ನೆಗಳಿಗೆ ಉತ್ತರಿಸುತ್ತೇನೆ.\n\n"
            "ನೀವು ನನ್ನನ್ನು ಈ ವಿಷಯಗಳ ಬಗ್ಗೆ ಕೇಳಬಹುದು:\n"
            "• **ಬೆಳೆ ಶಿಫಾರಸು** – ಉದಾ: 'ನನ್ನ ಜಮೀನಿಗೆ ಯಾವ ಬೆಳೆ ಸೂಕ್ತ?'\n"
            "• **ರೋಗ ಮತ್ತು ಕೀಟ ನಿರ್ವಹಣೆ** – ಉದಾ: 'ಎಲೆಗಳು ಹಳದಿಯಾಗಲು ಕಾರಣವೇನು?'\n"
            "• **ರಸಗೊಬ್ಬರ ಸಲಹೆ** – ಉದಾ: 'ಭತ್ತಕ್ಕೆ ಯಾವ ಗೊಬ್ಬರ ಹಾಕಬೇಕು?'\n"
            "• **ಸ್ಮಾರ್ಟ್ ನೀರಾವರಿ** – ಉದಾ: 'ಇಂದು ನೀರು ಹಾಯಿಸಬೇಕೆ?'\n"
            "• **ಮಣ್ಣಿನ ಫಲವತ್ತತೆ** – ಉದಾ: 'ಮಣ್ಣಿನ ಆರೋಗ್ಯ ಹೇಗೆ ಸುಧಾರಿಸುವುದು?'\n"
            "• **ಇಳುವರಿ ಅಂದಾಜು** – ಉದಾ: 'ಗೋಧಿ ಇಳುವರಿ ಎಷ್ಟಿರಬಹುದು?'\n\n"
            "ದಯವಿಟ್ಟು ನಿಮ್ಮ ಕೃಷಿ ಪ್ರಶ್ನೆಯನ್ನು ಕೇಳಿ!"
        )
    elif language == "mr":
        return (
            "मी **CropSense AI**, तुमचा शेतीविषयक मार्गदर्शक आहे. मी प्रामुख्याने शेतीशी संबंधित प्रश्नांची उत्तरे देतो.\n\n"
            "तुम्ही मला खालील विषयांवर विचारू शकता:\n"
            "• **पीक शिफारस** – उदा. 'काळी मातीसाठी कोणते पीक योग्य आहे?'\n"
            "• **रोग व कीड नियंत्रण** – उदा. 'टोमॅटोची पाने पिवळी का पडत आहेत?'\n"
            "• **खत व्यवस्थापन** – उदा. 'NPK 19:19:19 आणि युरियामध्ये काय फरक आहे?'\n"
            "• **सिंचन सल्ला** – उदा. 'आज पिकाला पाणी द्यावे का?'\n"
            "• **जमिनीची सुपीकता** – उदा. 'मातीची सुपीकता कशी सुधारावी?'\n"
            "• **उत्पादन अंदाज** – उदा. 'हेक्टरी गव्हाचे उत्पादन किती होईल?'\n\n"
            "कृपया आपला प्रश्न शेतीविषयक शब्दांमध्ये विचारा!"
        )
    else:
        return (
            "I am **CropSense AI**, your specialized agricultural advisor. I focus exclusively on farming and agronomic inquiries.\n\n"
            "You can ask me questions about:\n"
            "• **Crop Recommendation** – e.g. 'Which crop should I sow in Kharif in black soil?'\n"
            "• **Disease & Pest Diagnosis** – e.g. 'Why are my tomato leaves turning yellow?'\n"
            "• **Fertilizer Guidance** – e.g. 'What is the difference between NPK 19:19:19 and urea?'\n"
            "• **Smart Irrigation** – e.g. 'Should I irrigate my crop today?'\n"
            "• **Soil Health** – e.g. 'How can I improve soil fertility?'\n"
            "• **Yield Estimates** – e.g. 'How much wheat yield can I expect per hectare?'\n"
            "• **Weather Information** – e.g. 'What is the weather and rain in Pune?'\n\n"
            "Please ask an agricultural or farming question and I will be glad to assist!"
        )


# ─── 7. Main Template & Response Dispatchers ──────────────────────────────────

def get_template_response(intent: str, language: str) -> str:
    """Get a template-based response for the detected intent (backward compatible)."""
    lang_key = language if language in SUPPORTED_LANGUAGES else "en"
    templates = RESPONSE_TEMPLATES.get(intent, RESPONSE_TEMPLATES["default"])
    return templates.get(lang_key, templates.get("en", ""))


async def generate_agricultural_response(
    message: str,
    language: str,
    intent: str,
    history: list[dict] | None = None,
) -> str:
    """Generate a rich, context-aware agricultural answer based on the query and detected intent."""
    lang_key = language if language in SUPPORTED_LANGUAGES else "en"
    query_norm = normalize_query_text(message)
    ctx = extract_agricultural_context(message, history=history)

    # 1. Follow-up query handling across ALL intents (why, how, what next, advantages, disadvantages, simple words, prevention, timing, safety, examples)
    if ctx.follow_up_type:
        return generate_contextual_followup_response(ctx, message, lang_key, intent)

    # 2. Conceptual action distinctions (seed testing vs treatment, disease vs deficiency, etc.)
    if ctx.concept_action:
        return generate_conceptual_distinction_response(ctx, message, lang_key, intent)

    # 3. General agricultural practice guidance (seed treatment, weed management, organic farming, etc.)
    if ctx.practice in ("seed_treatment", "weed_management", "organic_farming") or "seed" in query_norm or "weed" in query_norm or "organic" in query_norm or "बीज" in message or "खरपतवार" in message or "जैविक" in message:
        return generate_general_agri_response(ctx, message, lang_key)

    # 3. Domain-specific substantive knowledge generators
    if intent == "fertilizer":
        return generate_fertilizer_knowledge_response(ctx, message, lang_key)
    elif intent == "disease_detection":
        return generate_disease_knowledge_response(ctx, message, lang_key)
    elif intent == "soil":
        return generate_soil_knowledge_response(ctx, message, lang_key)
    elif intent == "irrigation":
        return generate_irrigation_knowledge_response(ctx, message, lang_key)
    elif intent == "yield":
        return generate_yield_knowledge_response(ctx, message, lang_key)
    elif intent == "crop_recommendation":
        return generate_crop_knowledge_response(ctx, message, lang_key)
    elif intent == "weather":
        return await get_rich_weather_response(message, lang_key)
    else:
        return get_rich_fallback_response(lang_key)


async def get_ai_response(
    user_message: str,
    language: str,
    detected_intent: str,
    history: list[dict] | None = None,
) -> str:
    """Generate response using optional Gemini API if configured, otherwise use rich agricultural engine."""
    if not GOOGLE_AI_API_KEY:
        return await generate_agricultural_response(user_message, language, detected_intent, history=history)
    try:
        async with httpx.AsyncClient(timeout=NLP_TIMEOUT_SECONDS) as client:
            payload = {"contents": [{"role": "user", "parts": [{"text": user_message}]}]}
            response = await client.post(f"{GEMINI_API_URL}?key={GOOGLE_AI_API_KEY}", json=payload)
            response.raise_for_status()
            data = response.json()
            return data.get("candidates", [{}])[0].get("content", {}).get("parts", [{}])[0].get("text", "")
    except Exception as exc:
        logger.error("Gemini API error: %s", exc)
        return await generate_agricultural_response(user_message, language, detected_intent, history=history)


# ─── 8. Main Entrypoint Function ─────────────────────────────────────────────

async def process_query(
    message: str,
    language: str = "en",
    history: list[dict] | None = None,
) -> dict:
    """
    Process a farmer query with intelligent intent detection, conversation context,
    and substantive agricultural response generation.
    """
    intent = detect_intent(message, language, history=history)
    response_text = await get_ai_response(message, language, intent, history=history)
    return {
        "success": True,
        "response": response_text,
        "intent": intent,
        "language": language,
        "source": "gemini" if GOOGLE_AI_API_KEY else "template",
    }
