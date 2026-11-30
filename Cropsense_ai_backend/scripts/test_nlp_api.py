#!/usr/bin/env python3
"""
CropSense AI — Multilingual NLP Tests
Tests Hindi response templates and intent detection across all 7 intents + fallback,
as well as regression tests for English, Kannada, and Marathi.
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


class MultilingualNlpServiceUnitTests(unittest.TestCase):
    """Unit tests for the NLP service functions."""

    SEVEN_INTENTS = [
        "crop_recommendation",
        "disease_detection",
        "irrigation",
        "soil",
        "weather",
        "fertilizer",
        "yield",
    ]

    def test_all_intents_have_hindi_templates(self) -> None:
        """Verify all 7 intents + default have non-empty Hindi templates."""
        for intent in self.SEVEN_INTENTS:
            self.assertIn(intent, RESPONSE_TEMPLATES, f"Intent {intent} missing from RESPONSE_TEMPLATES")
            self.assertIn("hi", RESPONSE_TEMPLATES[intent], f"Hindi template missing for {intent}")
            template = RESPONSE_TEMPLATES[intent]["hi"]
            self.assertTrue(len(template.strip()) > 0, f"Hindi template empty for {intent}")
            # Ensure it contains Devanagari characters
            has_devanagari = any("\u0900" <= ch <= "\u097F" for ch in template)
            self.assertTrue(has_devanagari, f"Hindi template for {intent} must contain Devanagari script")

        # Check default fallback template
        self.assertIn("default", RESPONSE_TEMPLATES)
        self.assertIn("hi", RESPONSE_TEMPLATES["default"])
        default_hi = RESPONSE_TEMPLATES["default"]["hi"]
        self.assertTrue(len(default_hi.strip()) > 0)
        self.assertTrue(any("\u0900" <= ch <= "\u097F" for ch in default_hi))

    def test_hindi_intent_detection_all_seven_intents(self) -> None:
        """Test Hindi intent detection for each of the 7 agricultural intents."""
        test_queries = {
            "crop_recommendation": "मेरी जमीन के लिए कौन सी फसल सबसे अच्छी रहेगी?",
            "disease_detection": "पौधे की पत्ती पर पीला रोग और धब्बे दिख रहे हैं",
            "irrigation": "खेत में आज सिंचाई कब करनी चाहिए?",
            "soil": "खेत की मिट्टी और जमीन का स्वास्थ्य कैसा है?",
            "weather": "आज का मौसम और बारिश का पूर्वानुमान क्या है?",
            "fertilizer": "गेहूं के लिए कौन सी यूरिया खाद और उर्वरक डालें?",
            "yield": "इस मौसम में फसल की कुल उपज और पैदावार कितनी होगी?",
        }

        for expected_intent, query in test_queries.items():
            detected = detect_intent(query, language="hi")
            self.assertEqual(
                detected,
                expected_intent,
                f"Expected intent '{expected_intent}' for Hindi query '{query}', got '{detected}'",
            )

    def test_hindi_default_fallback(self) -> None:
        """Test that unrelated or out-of-scope Hindi queries fall back to 'default'."""
        query = "मुझे कल सिनेमा देखने जाना है और क्रिकेट मैच खेलना है"
        detected = detect_intent(query, language="hi")
        self.assertEqual(detected, "default")
        template = get_template_response("default", "hi")
        self.assertIn("मदद", template)

    def test_hindi_template_response_retrieval(self) -> None:
        """Verify get_template_response returns correct Hindi template for each intent."""
        for intent in self.SEVEN_INTENTS:
            response = get_template_response(intent, "hi")
            self.assertTrue(len(response) > 20)
            self.assertEqual(response, RESPONSE_TEMPLATES[intent]["hi"])

    def test_regression_english_intents(self) -> None:
        """Regression test for English intent detection."""
        test_queries = {
            "crop_recommendation": "What is the best crop to grow here?",
            "disease_detection": "The plant leaves have fungal disease and yellow spots",
            "irrigation": "Should I irrigate my field today or wait?",
            "soil": "What is the nitrogen and phosphorus level of my soil?",
            "weather": "What is the temperature and weather forecast for tomorrow?",
            "fertilizer": "Which fertilizer and urea should I apply to my crops?",
            "yield": "What is the expected yield and production per hectare?",
        }
        for expected_intent, query in test_queries.items():
            detected = detect_intent(query, language="en")
            self.assertEqual(detected, expected_intent)
            resp = get_template_response(expected_intent, "en")
            self.assertTrue(len(resp) > 0)

    def test_regression_kannada_intents(self) -> None:
        """Regression test for Kannada intent detection."""
        test_queries = {
            "crop_recommendation": "ನನ್ನ ಜಮೀನಿಗೆ ಯಾವ ಬೆಳೆ ಸೂಕ್ತ?",
            "disease_detection": "ಎಲೆಗಳಲ್ಲಿ ಹಳದಿ ರೋಗ ಮತ್ತು ಕೀಟ ಬಂದಿದೆ",
            "irrigation": "ಇಂದು ಜಮೀನಿಗೆ ನೀರಾವರಿ ಮತ್ತು ಸಿಂಚನ ಮಾಡಬೇಕೆ?",
            "soil": "ನನ್ನ ಜಮೀನಿನ ಮಣ್ಣಿನ ಗುಣಮಟ್ಟ ಹೇಗಿದೆ?",
            "weather": "ಇಂದಿನ ಹವಾಮಾನ ಮತ್ತು ಮಳೆ ಮುನ್ಸೂಚನೆ ಏನು?",
            "fertilizer": "ಬೆಳೆಗೆ ಯಾವ ಗೊಬ್ಬರ ಮತ್ತು ಯೂರಿಯಾ ಹಾಕಬೇಕು?",
            "yield": "ಈ ವರ್ಷ ಎಷ್ಟು ಬೆಳೆ ಇಳುವರಿ ಮತ್ತು ಉತ್ಪಾದನ ಬರುತ್ತದೆ?",
        }
        for expected_intent, query in test_queries.items():
            detected = detect_intent(query, language="kn")
            self.assertEqual(detected, expected_intent)
            resp = get_template_response(expected_intent, "kn")
            self.assertTrue(len(resp) > 0)

    def test_regression_marathi_intents(self) -> None:
        """Regression test for Marathi intent detection."""
        test_queries = {
            "crop_recommendation": "माझ्या शेतीत कोणते पीक लावावे?",
            "disease_detection": "झाडांच्या पानांवर पिवळी बुरशी आणि रोग पडला आहे",
            "irrigation": "शेताला आज पाणी सिंचन करावे का?",
            "soil": "शेतातील मातीची सुपीकता कशी तपासावी?",
            "weather": "आजचा पाऊस आणि हवामान अंदाज काय आहे?",
            "fertilizer": "पिकासाठी कोणते खत आणि युरिया वापरावे?",
            "yield": "या हंगामात एकूण कापणी आणि उत्पादन किती होईल?",
        }
        for expected_intent, query in test_queries.items():
            detected = detect_intent(query, language="mr")
            self.assertEqual(detected, expected_intent)
            resp = get_template_response(expected_intent, "mr")
            self.assertTrue(len(resp) > 0)

    def test_supported_languages(self) -> None:
        """Ensure en, hi, kn, mr are all in SUPPORTED_LANGUAGES."""
        for lang in ("en", "hi", "kn", "mr"):
            self.assertIn(lang, SUPPORTED_LANGUAGES)


class MultilingualNlpEndpointApiTests(unittest.TestCase):
    """Integration tests for the /api/nlp/query endpoint."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.client_context = TestClient(app)
        cls.client = cls.client_context.__enter__()

    @classmethod
    def tearDownClass(cls) -> None:
        cls.client_context.__exit__(None, None, None)

    def test_hindi_query_all_seven_intents_api(self) -> None:
        """Test API endpoint response for all 7 intents in Hindi."""
        intents_and_queries = [
            ("crop_recommendation", "मुझे कौन सी फसल उगानी चाहिए?"),
            ("disease_detection", "फसल पर कीट और रोग लग गया है"),
            ("irrigation", "फसल में सिंचाई और पानी कब देना है?"),
            ("soil", "खेत की मिट्टी का स्वास्थ्य कैसा है?"),
            ("weather", "आज का मौसम और तापमान कैसा रहेगा?"),
            ("fertilizer", "फसल के लिए उपयुक्त खाद और यूरिया बताएं"),
            ("yield", "इस वर्ष कुल फसल उपज कितनी होगी?"),
        ]

        for expected_intent, message in intents_and_queries:
            response = self.client.post(
                "/api/nlp/query",
                json={"message": message, "language": "hi"},
            )
            self.assertEqual(response.status_code, 200, f"Failed for {expected_intent}: {response.text}")
            data = response.json()
            self.assertTrue(data["success"])
            self.assertEqual(data["language"], "hi")
            self.assertEqual(data["intent"], expected_intent)
            self.assertTrue(len(data["response"]) > 0)
            self.assertIn(data["source"], ["template", "gemini"])
            # Verify Hindi text returned
            self.assertTrue(
                any("\u0900" <= ch <= "\u097F" for ch in data["response"]),
                f"Response for {expected_intent} should contain Devanagari Hindi text",
            )

    def test_hindi_fallback_api(self) -> None:
        """Test API fallback response in Hindi for unhandled questions."""
        response = self.client.post(
            "/api/nlp/query",
            json={"message": "आज कौन सी फिल्म देखनी चाहिए?", "language": "hi"},
        )
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertTrue(data["success"])
        self.assertEqual(data["intent"], "default")
        self.assertEqual(data["language"], "hi")
        self.assertIn("कृषि", data["response"])

    def test_multilingual_regression_api(self) -> None:
        """Regression test for API queries in en, kn, and mr."""
        cases = [
            ("en", "Which crop should I grow?", "crop_recommendation"),
            ("kn", "ಯಾವ ಬೆಳೆ ಬೆಳೆಯಬೇಕು?", "crop_recommendation"),
            ("mr", "कोणते पीक लावावे?", "crop_recommendation"),
            ("en", "Should I irrigate the fields today?", "irrigation"),
            ("kn", "ಇಂದು ಹೊಲಕ್ಕೆ ನೀರಾವರಿ ಮಾಡಬೇಕೆ?", "irrigation"),
            ("mr", "शेताला आज पाणी सिंचन करावे का?", "irrigation"),
        ]
        for lang, msg, exp_intent in cases:
            res = self.client.post(
                "/api/nlp/query",
                json={"message": msg, "language": lang},
            )
            self.assertEqual(res.status_code, 200)
            data = res.json()
            self.assertTrue(data["success"])
            self.assertEqual(data["language"], lang)
            self.assertEqual(data["intent"], exp_intent)
            self.assertTrue(len(data["response"]) > 0)

    def test_api_validation_errors(self) -> None:
        """Verify 422 error on empty message or unsupported language."""
        # Empty message
        res_empty = self.client.post("/api/nlp/query", json={"message": "", "language": "hi"})
        self.assertEqual(res_empty.status_code, 422)

        # Unsupported language
        res_invalid_lang = self.client.post("/api/nlp/query", json={"message": "Crop", "language": "fr"})
        self.assertEqual(res_invalid_lang.status_code, 422)

        # Missing message field
        res_missing = self.client.post("/api/nlp/query", json={"language": "hi"})
        self.assertEqual(res_missing.status_code, 422)


if __name__ == "__main__":
    unittest.main(verbosity=2)
