#!/usr/bin/env python3
"""
CropSense AI — Comprehensive Multilingual NLP Test Suite
Tests:
- All 7 agricultural intents with >= 10 diverse questions each (>= 70 intent tests)
- English, Hindi, Kannada, and Marathi coverage
- Mixed-language (Hinglish/transliterated) questions
- Misspelled farmer questions
- Overlapping terms (fertilizer vs soil vs nitrogen)
- Multi-turn conversation context and follow-up handling
- Unsupported out-of-domain questions
- Input validation & HTTP 422 error checks
- Full request-to-response flow and response content relevance
"""

import sys
import unittest
from pathlib import Path

BACKEND_ROOT = Path(__file__).resolve().parent.parent
if str(BACKEND_ROOT) not in sys.path:
    sys.path.insert(0, str(BACKEND_ROOT))

from fastapi.testclient import TestClient

from app.main import app
from app.services.nlp_service import (
    INTENT_KEYWORDS,
    RESPONSE_TEMPLATES,
    SUPPORTED_LANGUAGES,
    detect_intent,
    get_template_response,
    process_query,
)


class ComprehensiveNlpIntentAndResponseTests(unittest.TestCase):
    """Tests all 7 intents with 10+ questions each, multi-language, and disambiguation."""

    # ── 1. CROP RECOMMENDATION (11 questions) ─────────────────────────
    CROP_QUESTIONS = [
        ("en", "Which crop should I grow in Kharif season in black soil?"),
        ("en", "Suggest the best crop for sandy loam soil with low water availability"),
        ("en", "What crop should I sow after harvesting wheat?"),
        ("en", "Which crop is most profitable to cultivate this season?"),
        ("hi", "काली मिट्टी में कौन सी फसल उगानी चाहिए?"),
        ("hi", "खरीफ सीजन के लिए सबसे अच्छी फसल कौन सी है?"),
        ("hi", "रबी के मौसम में क्या फसल लगाएं?"),
        ("kn", "ಕಪ್ಪು ಮಣ್ಣಿಗೆ ಯಾವ ಬೆಳೆ ಸೂಕ್ತ?"),
        ("kn", "ಖಾರಿಫ್ ಹಂಗಾಮಿನಲ್ಲಿ ಯಾವ ಬೆಳೆ ಬೆಳೆಯಬೇಕು?"),
        ("mr", "माझ्या शेतात कोणते पीक लावावे?"),
        ("mr", "खरीप हंगामासाठी उत्तम पीक कोणते?"),
    ]

    # ── 2. DISEASE DETECTION (11 questions) ───────────────────────────
    DISEASE_QUESTIONS = [
        ("en", "Why are my tomato leaves turning yellow?"),
        ("en", "There are brown spots and concentric rings on potato leaves"),
        ("en", "My wheat plants are wilting and drying up rapidly"),
        ("en", "What causes powdery mildew fungal infection on leaves?"),
        ("hi", "टमाटर की पत्तियां पीली क्यों पड़ रही हैं?"),
        ("hi", "धान की पत्तियों पर भूरे धब्बे और फफूंद दिख रहे हैं"),
        ("hi", "पौधे में कीट लग गए हैं और पत्ती मुड़ रही है"),
        ("kn", "ಎಲೆಗಳು ಹಳದಿಯಾಗುತ್ತಿವೆ ಮತ್ತು ಚುಕ್ಕೆಗಳಿವೆ"),
        ("kn", "ಗಿಡಗಳಿಗೆ ಶಿಲೀಂಧ್ರ ರೋಗ ಮತ್ತು ಕೀಟ ಬಾಧೆ ಬಂದಿದೆ"),
        ("mr", "टोमॅटोची पाने पिवळी का पडत आहेत?"),
        ("mr", "पानांवर काळे डाग आणि करपा रोग पडला आहे"),
    ]

    # ── 3. IRRIGATION (11 questions) ──────────────────────────────────
    IRRIGATION_QUESTIONS = [
        ("en", "Should I irrigate my crop today?"),
        ("en", "How much water does wheat need during CRI crown root stage?"),
        ("en", "When is the best time of day to water vegetables?"),
        ("en", "How to know if the soil moisture level needs irrigation?"),
        ("hi", "क्या मुझे आज अपने खेत में सिंचाई करनी चाहिए?"),
        ("hi", "धान की फसल में पानी कब और कितना देना चाहिए?"),
        ("hi", "बारिश के बाद ड्रिप से सिंचाई कब करें?"),
        ("kn", "ಇಂದು ಬೆಳೆಗೆ ನೀರಾವರಿ ಮಾಡಬೇಕೆ?"),
        ("kn", "ಹನಿ ನೀರಾವರಿ ಯಾವಾಗ ಮತ್ತು ಎಷ್ಟು ಸಮಯ ಮಾಡಬೇಕು?"),
        ("mr", "आज शेताला पाणी द्यावे का?"),
        ("mr", "पिकाला किती पाणी आणि सिंचन करावे?"),
    ]

    # ── 4. SOIL HEALTH (11 questions) ─────────────────────────────────
    SOIL_QUESTIONS = [
        ("en", "How can I improve soil fertility?"),
        ("en", "My soil pH is 8.5, how do I treat alkaline soil?"),
        ("en", "How to increase organic carbon in agricultural soil?"),
        ("en", "What are the benefits of green manuring with dhaincha?"),
        ("hi", "खेत की मिट्टी की उर्वरता और उपजाऊ शक्ति कैसे बढ़ाएं?"),
        ("hi", "मिट्टी की जांच (Soil Test) कैसे और कब करवानी चाहिए?"),
        ("hi", "क्षारीय मिट्टी का सुधार जिप्सम से कैसे करें?"),
        ("kn", "ಮಣ್ಣಿನ ಫಲವತ್ತತೆ ಮತ್ತು ಆರೋಗ್ಯ ಹೇಗೆ ಸುಧಾರಿಸುವುದು?"),
        ("kn", "ಮಣ್ಣಿನ ಪಿಹೆಚ್ ಪರೀಕ್ಷೆ ಹೇಗೆ ಮಾಡುವುದು?"),
        ("mr", "जमिनीची सुपीकता कशी सुधारावी?"),
        ("mr", "माती परीक्षण कसे करावे आणि सामू कसा सुधारावा?"),
    ]

    # ── 5. WEATHER INFORMATION (11 questions) ─────────────────────────
    WEATHER_QUESTIONS = [
        ("en", "What is the weather and temperature in Pune today?"),
        ("en", "Will it rain tomorrow in Delhi?"),
        ("en", "What is the humidity and rain forecast for my location?"),
        ("en", "Is there a heatwave warning for tomorrow?"),
        ("hi", "पुणे में आज का मौसम और बारिश का पूर्वानुमान क्या है?"),
        ("hi", "कल दिल्ली में तापमान और मौसम कैसा रहेगा?"),
        ("hi", "आज बारिश होगी या मौसम साफ रहेगा?"),
        ("kn", "ಬೆಂಗಳೂರಿನಲ್ಲಿ ಇಂದಿನ ಹವಾಮಾನ ಮತ್ತು ಮಳೆ ಹೇಗಿದೆ?"),
        ("kn", "ನಾಳೆ ಮಳೆ ಬರುವ ಸಾಧ್ಯತೆ ಇದೆಯೇ?"),
        ("mr", "पुण्यात आजचे हवामान आणि पाऊस कसा असेल?"),
        ("mr", "उद्याचे तापमान आणि पावसाचा अंदाज काय आहे?"),
    ]

    # ── 6. FERTILIZER (11 questions) ──────────────────────────────────
    FERTILIZER_QUESTIONS = [
        ("en", "Which fertilizer should I use for rice if my soil has low nitrogen?"),
        ("en", "What is the difference between NPK 19:19:19 and urea?"),
        ("en", "How much DAP and urea should I apply for wheat per acre?"),
        ("en", "When should I apply potassium and zinc fertilizer?"),
        ("hi", "धान में यदि नाइट्रोजन कम हो तो कौन सी खाद डालें?"),
        ("hi", "NPK 19:19:19 और यूरिया में क्या अंतर है?"),
        ("hi", "गेहूं के लिए डीएपी और यूरिया खाद का सही समय क्या है?"),
        ("kn", "ಭತ್ತಕ್ಕೆ ಸಾರಜನಕ ಕೊರತೆ ಇದ್ದರೆ ಯಾವ ಗೊಬ್ಬರ ಹಾಕಬೇಕು?"),
        ("kn", "NPK 19:19:19 ಮತ್ತು ಯೂರಿಯಾ ನಡುವಿನ ವ್ಯತ್ಯಾಸವೇನು?"),
        ("mr", "भातामध्ये नायट्रोजन कमी असल्यास कोणते खत वापरावे?"),
        ("mr", "NPK 19:19:19 आणि युरियामध्ये काय फरक आहे?"),
    ]

    # ── 7. YIELD (11 questions) ───────────────────────────────────────
    YIELD_QUESTIONS = [
        ("en", "How much wheat yield can I expect per hectare?"),
        ("en", "What is the average production of irrigated rice per acre?"),
        ("en", "How to maximize maize crop yield per hectare?"),
        ("en", "What factors govern cotton harvest output?"),
        ("hi", "प्रति हेक्टेयर गेहूं की औसत पैदावार कितनी होती है?"),
        ("hi", "एक एकड़ में धान की कितनी उपज मिल सकती है?"),
        ("hi", "मक्का की फसल का कुल उत्पादन कैसे बढ़ाएं?"),
        ("kn", "ಪ್ರತಿ ಹೆಕ್ಟೇರ್ ಗೋಧಿ ಇಳುವರಿ ಎಷ್ಟಿರಬಹುದು?"),
        ("kn", "ಒಂದು ಎಕರೆಗೆ ಭತ್ತದ ಉತ್ಪಾದನೆ ಎಷ್ಟು ಬರುತ್ತದೆ?"),
        ("mr", "प्रति हेक्टरी गव्हाचे सरासरी उत्पादन किती होते?"),
        ("mr", "एकरला भाताचे किती उत्पन्न मिळू शकते?"),
    ]

    def test_crop_recommendation_all_ten_plus_queries(self) -> None:
        """Verify at least 10 crop recommendation questions resolve to crop_recommendation."""
        self.assertGreaterEqual(len(self.CROP_QUESTIONS), 10)
        for lang, query in self.CROP_QUESTIONS:
            detected = detect_intent(query, lang)
            self.assertEqual(detected, "crop_recommendation", f"Failed on: {query} ({lang})")

    def test_disease_detection_all_ten_plus_queries(self) -> None:
        """Verify at least 10 disease detection questions resolve to disease_detection."""
        self.assertGreaterEqual(len(self.DISEASE_QUESTIONS), 10)
        for lang, query in self.DISEASE_QUESTIONS:
            detected = detect_intent(query, lang)
            self.assertEqual(detected, "disease_detection", f"Failed on: {query} ({lang})")

    def test_irrigation_all_ten_plus_queries(self) -> None:
        """Verify at least 10 irrigation questions resolve to irrigation."""
        self.assertGreaterEqual(len(self.IRRIGATION_QUESTIONS), 10)
        for lang, query in self.IRRIGATION_QUESTIONS:
            detected = detect_intent(query, lang)
            self.assertEqual(detected, "irrigation", f"Failed on: {query} ({lang})")

    def test_soil_all_ten_plus_queries(self) -> None:
        """Verify at least 10 soil health questions resolve to soil."""
        self.assertGreaterEqual(len(self.SOIL_QUESTIONS), 10)
        for lang, query in self.SOIL_QUESTIONS:
            detected = detect_intent(query, lang)
            self.assertEqual(detected, "soil", f"Failed on: {query} ({lang})")

    def test_weather_all_ten_plus_queries(self) -> None:
        """Verify at least 10 weather questions resolve to weather."""
        self.assertGreaterEqual(len(self.WEATHER_QUESTIONS), 10)
        for lang, query in self.WEATHER_QUESTIONS:
            detected = detect_intent(query, lang)
            self.assertEqual(detected, "weather", f"Failed on: {query} ({lang})")

    def test_fertilizer_all_ten_plus_queries(self) -> None:
        """Verify at least 10 fertilizer questions resolve to fertilizer."""
        self.assertGreaterEqual(len(self.FERTILIZER_QUESTIONS), 10)
        for lang, query in self.FERTILIZER_QUESTIONS:
            detected = detect_intent(query, lang)
            self.assertEqual(detected, "fertilizer", f"Failed on: {query} ({lang})")

    def test_yield_all_ten_plus_queries(self) -> None:
        """Verify at least 10 yield questions resolve to yield."""
        self.assertGreaterEqual(len(self.YIELD_QUESTIONS), 10)
        for lang, query in self.YIELD_QUESTIONS:
            detected = detect_intent(query, lang)
            self.assertEqual(detected, "yield", f"Failed on: {query} ({lang})")

    def test_misspelled_and_transliterated_queries(self) -> None:
        """Test resilience to common farmer misspellings and mixed/transliterated input."""
        cases = [
            ("which feertilizer for wheat with low nitrogen", "en", "fertilizer"),
            ("tamatar leaves turning peela what disease", "en", "disease_detection"),
            ("should i do irigation today if rain is forecast", "en", "irrigation"),
            ("wheat ka yeild per hectare kitna hota hai", "hi", "yield"),
            ("mitti ki fertility kaise improve kare green manure se", "hi", "soil"),
            ("weather in pune today rain forecast", "en", "weather"),
        ]
        for query, lang, expected in cases:
            detected = detect_intent(query, lang)
            self.assertEqual(detected, expected, f"Failed on misspelled/mixed: {query}")

    def test_overlapping_terms_disambiguation(self) -> None:
        """Verify questions with overlapping keywords (soil, nitrogen, fertilizer, etc.) resolve accurately."""
        # Mentions soil, nitrogen, rice, fertilizer -> Must be fertilizer!
        q1 = "Which fertilizer should I use for rice if my soil has low nitrogen?"
        self.assertEqual(detect_intent(q1, "en"), "fertilizer")

        # Mentions soil, fertility, compost -> Must be soil!
        q2 = "How can I improve soil fertility with compost?"
        self.assertEqual(detect_intent(q2, "en"), "soil")

        # Mentions NPK and urea -> Must be fertilizer!
        q3 = "What is the difference between NPK 19:19:19 and urea?"
        self.assertEqual(detect_intent(q3, "en"), "fertilizer")

        # Mentions wheat, hectare, expected -> Must be yield!
        q4 = "How much wheat yield can I expect per hectare?"
        self.assertEqual(detect_intent(q4, "en"), "yield")

        # Mentions tomato, leaves, yellow -> Must be disease_detection!
        q5 = "Why are my tomato leaves turning yellow?"
        self.assertEqual(detect_intent(q5, "en"), "disease_detection")

    def test_unsupported_out_of_domain_queries(self) -> None:
        """Verify non-agricultural questions fall back to 'default'."""
        unsupported = [
            "Who is the prime minister of India?",
            "Write python code for a calculator",
            "Which movie or film should I watch this weekend?",
            "What was the cricket match score yesterday?",
            "How to bake a chocolate cake at home?",
            "Tell me about the stock market and bitcoin prices",
        ]
        for query in unsupported:
            detected = detect_intent(query, "en")
            self.assertEqual(detected, "default", f"Expected 'default' for non-agri query: '{query}', got: '{detected}'")


class ComprehensiveConversationalContextTests(unittest.TestCase):
    """Tests multi-turn context and follow-up handling."""

    def test_followup_context_low_nitrogen_after_rice_fertilizer(self) -> None:
        """User asks about rice fertilizer, then follow-up: 'What about if nitrogen is low?'."""
        history = [
            {"role": "user", "text": "Which fertilizer is suitable for rice?"},
            {"role": "assistant", "text": "For rice, balanced NPK is recommended."},
        ]
        followup = "What about if nitrogen is low?"
        detected = detect_intent(followup, language="en", history=history)
        self.assertEqual(detected, "fertilizer")

    def test_followup_context_water_after_crop(self) -> None:
        """User asks about tomato disease, then follow-up: 'And how much water does it need?'."""
        history = [
            {"role": "user", "text": "Why are my tomato leaves turning yellow?"},
            {"role": "assistant", "text": "Check for nitrogen deficiency or overwatering."},
        ]
        followup = "And how much water does it need?"
        detected = detect_intent(followup, language="en", history=history)
        self.assertEqual(detected, "irrigation")

    def test_followup_context_yield_after_crop(self) -> None:
        """User asks about wheat sowing, then follow-up: 'How much harvest can I expect?'."""
        history = [
            {"role": "user", "text": "Which crop should I sow in winter?"},
            {"role": "assistant", "text": "Wheat is an excellent choice for Rabi."},
        ]
        followup = "How much harvest can I expect?"
        detected = detect_intent(followup, language="en", history=history)
        self.assertEqual(detected, "yield")


class ComprehensiveEndpointIntegrationTests(unittest.TestCase):
    """Full HTTP API client tests for /api/nlp/query with substantive response validation."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.client_context = TestClient(app)
        cls.client = cls.client_context.__enter__()

    @classmethod
    def tearDownClass(cls) -> None:
        cls.client_context.__exit__(None, None, None)

    def test_substantive_response_low_nitrogen_rice(self) -> None:
        """Test question: Which fertilizer should I use for rice if my soil has low nitrogen?"""
        res = self.client.post(
            "/api/nlp/query",
            json={
                "message": "Which fertilizer should I use for rice if my soil has low nitrogen?",
                "language": "en",
            },
        )
        self.assertEqual(res.status_code, 200)
        data = res.json()
        self.assertEqual(data["intent"], "fertilizer")
        self.assertIn("Nitrogen", data["response"])
        self.assertIn("Urea", data["response"])
        # Ensure it explains deficiency and split application
        self.assertIn("deficiency", data["response"].lower())
        self.assertIn("split", data["response"].lower())

    def test_substantive_response_yellow_tomato_leaves(self) -> None:
        """Test question: Why are my tomato leaves turning yellow?"""
        res = self.client.post(
            "/api/nlp/query",
            json={
                "message": "Why are my tomato leaves turning yellow?",
                "language": "en",
            },
        )
        self.assertEqual(res.status_code, 200)
        data = res.json()
        self.assertEqual(data["intent"], "disease_detection")
        resp_text = data["response"].lower()
        self.assertTrue("nitrogen" in resp_text or "deficiency" in resp_text)
        self.assertTrue("watering" in resp_text or "drainage" in resp_text)
        self.assertTrue("blight" in resp_text or "fungal" in resp_text or "disease" in resp_text)

    def test_substantive_response_npk_vs_urea(self) -> None:
        """Test question: What is the difference between NPK 19:19:19 and urea?"""
        res = self.client.post(
            "/api/nlp/query",
            json={
                "message": "What is the difference between NPK 19:19:19 and urea?",
                "language": "en",
            },
        )
        self.assertEqual(res.status_code, 200)
        data = res.json()
        self.assertEqual(data["intent"], "fertilizer")
        resp_text = data["response"]
        self.assertIn("46%", resp_text)
        self.assertIn("19%", resp_text)

    def test_substantive_response_soil_fertility(self) -> None:
        """Test question: How can I improve soil fertility?"""
        res = self.client.post(
            "/api/nlp/query",
            json={
                "message": "How can I improve soil fertility?",
                "language": "en",
            },
        )
        self.assertEqual(res.status_code, 200)
        data = res.json()
        self.assertEqual(data["intent"], "soil")
        resp_text = data["response"].lower()
        self.assertTrue("organic" in resp_text or "manure" in resp_text)
        self.assertTrue("test" in resp_text)
        self.assertTrue("rotation" in resp_text or "green manure" in resp_text)

    def test_substantive_response_wheat_yield(self) -> None:
        """Test question: How much wheat yield can I expect per hectare?"""
        res = self.client.post(
            "/api/nlp/query",
            json={
                "message": "How much wheat yield can I expect per hectare?",
                "language": "en",
            },
        )
        self.assertEqual(res.status_code, 200)
        data = res.json()
        self.assertEqual(data["intent"], "yield")
        resp_text = data["response"]
        self.assertTrue("tonnes" in resp_text.lower() or "ton" in resp_text.lower())
        self.assertTrue("Yield Prediction" in resp_text)

    def test_substantive_response_irrigate_today(self) -> None:
        """Test question: Should I irrigate my crop today?"""
        res = self.client.post(
            "/api/nlp/query",
            json={
                "message": "Should I irrigate my crop today?",
                "language": "en",
            },
        )
        self.assertEqual(res.status_code, 200)
        data = res.json()
        self.assertEqual(data["intent"], "irrigation")
        resp_text = data["response"].lower()
        self.assertTrue("rain" in resp_text or "weather" in resp_text)
        self.assertTrue("moisture" in resp_text or "feel test" in resp_text)

    def test_live_weather_query_in_pune(self) -> None:
        """Test question: What is the weather in Pune today?"""
        res = self.client.post(
            "/api/nlp/query",
            json={
                "message": "What is the weather in Pune today?",
                "language": "en",
            },
        )
        self.assertEqual(res.status_code, 200)
        data = res.json()
        self.assertEqual(data["intent"], "weather")
        self.assertTrue(len(data["response"]) > 0)

    def test_conversational_history_api(self) -> None:
        """Test API request carrying multi-turn history."""
        payload = {
            "message": "What about if nitrogen is low?",
            "language": "en",
            "history": [
                {"role": "user", "text": "Which fertilizer should I use for rice?"},
                {"role": "assistant", "text": "For rice, balanced NPK is recommended."},
            ],
        }
        res = self.client.post("/api/nlp/query", json=payload)
        self.assertEqual(res.status_code, 200)
        data = res.json()
        self.assertEqual(data["intent"], "fertilizer")
        self.assertIn("Nitrogen", data["response"])

    def test_multilingual_hindi_response(self) -> None:
        """Test Hindi response formatting and Devanagari script."""
        res = self.client.post(
            "/api/nlp/query",
            json={"message": "धान में यदि नाइट्रोजन कम हो तो कौन सी खाद डालें?", "language": "hi"},
        )
        self.assertEqual(res.status_code, 200)
        data = res.json()
        self.assertEqual(data["intent"], "fertilizer")
        self.assertEqual(data["language"], "hi")
        self.assertIn("यूरिया", data["response"])
        self.assertTrue(any("\u0900" <= ch <= "\u097F" for ch in data["response"]))

    def test_multilingual_kannada_response(self) -> None:
        """Test Kannada response formatting and Kannada script."""
        res = self.client.post(
            "/api/nlp/query",
            json={"message": "ಮಣ್ಣಿನ ಫಲವತ್ತತೆ ಹೇಗೆ ಸುಧಾರಿಸುವುದು?", "language": "kn"},
        )
        self.assertEqual(res.status_code, 200)
        data = res.json()
        self.assertEqual(data["intent"], "soil")
        self.assertEqual(data["language"], "kn")
        self.assertTrue(any("\u0C80" <= ch <= "\u0CFF" for ch in data["response"]))

    def test_multilingual_marathi_response(self) -> None:
        """Test Marathi response formatting and Marathi text."""
        res = self.client.post(
            "/api/nlp/query",
            json={"message": "टोमॅटोची पाने पिवळी का पडत आहेत?", "language": "mr"},
        )
        self.assertEqual(res.status_code, 200)
        data = res.json()
        self.assertEqual(data["intent"], "disease_detection")
        self.assertEqual(data["language"], "mr")
        self.assertIn("पाने", data["response"])

    def test_unsupported_question_fallback_api(self) -> None:
        """Test unsupported query returns informative agricultural fallback."""
        res = self.client.post(
            "/api/nlp/query",
            json={"message": "Who won the cricket world cup?", "language": "en"},
        )
        self.assertEqual(res.status_code, 200)
        data = res.json()
        self.assertEqual(data["intent"], "default")
        self.assertIn("agricultural advisor", data["response"].lower())

    def test_input_validation_errors_api(self) -> None:
        """Test HTTP 422 on invalid / empty inputs."""
        # Empty string
        res = self.client.post("/api/nlp/query", json={"message": "", "language": "en"})
        self.assertEqual(res.status_code, 422)

        # Invalid language code
        res = self.client.post("/api/nlp/query", json={"message": "Hello", "language": "de"})
        self.assertEqual(res.status_code, 422)


if __name__ == "__main__":
    unittest.main(verbosity=2)
