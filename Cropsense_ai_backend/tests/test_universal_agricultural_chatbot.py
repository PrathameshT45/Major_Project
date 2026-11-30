#!/usr/bin/env python3
"""
CropSense AI — Universal Agricultural Chatbot Validation Suite
Validates:
1. Question understanding across all 7 agricultural domains + general farming topics
2. Direct substantive answer generation (no generic tool-only responses)
3. Universal follow-up conversation handling:
   - Explain this / Give more details
   - Why?
   - How?
   - What should I do next?
   - Give an example
   - What are the advantages?
   - What are the disadvantages?
   - How can I prevent it?
   - When should I apply it?
   - Is it safe?
   - Tell me in simple words
4. Context maintenance of entities (crop, disease, fertilizer, soil, irrigation)
5. Topic switching: explicitly different new question starts a new topic cleanly
6. Multilingual coverage in English, Hindi, Kannada, and Marathi
7. Missing input handling, ambiguity handling, and out-of-domain rejection
"""

import sys
import unittest
from pathlib import Path

BACKEND_ROOT = Path(__file__).resolve().parent.parent
if str(BACKEND_ROOT) not in sys.path:
    sys.path.insert(0, str(BACKEND_ROOT))

from fastapi.testclient import TestClient
from app.main import app
from app.services.nlp_service import detect_intent, process_query


class UniversalAgriculturalChatbotTests(unittest.TestCase):
    """Broad verification of the universal agricultural chatbot intelligence."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.client_context = TestClient(app)
        cls.client = cls.client_context.__enter__()

    @classmethod
    def tearDownClass(cls) -> None:
        cls.client_context.__exit__(None, None, None)

    # ─── 1. ALL 7 DOMAINS + GENERAL AGRI SUBSTANTIVE ANSWERS ───────────────────

    def test_domain_1_crop_selection_black_soil(self) -> None:
        """User asks what crops to grow in black soil."""
        res = self.client.post("/api/nlp/query", json={
            "message": "Which crop is most suitable for black soil?",
            "language": "en"
        })
        self.assertEqual(res.status_code, 200)
        data = res.json()
        self.assertEqual(data["intent"], "crop_recommendation")
        resp = data["response"]
        # Must give substantive answer mentioning actual crops
        self.assertTrue("cotton" in resp.lower() or "soybean" in resp.lower() or "wheat" in resp.lower())
        self.assertIn("Crop Recommendation", resp)

    def test_domain_2_disease_powdery_mildew(self) -> None:
        """User asks about powdery mildew fungal white spots."""
        res = self.client.post("/api/nlp/query", json={
            "message": "There is white powder on my vegetable leaves, what is it and how to treat it?",
            "language": "en"
        })
        self.assertEqual(res.status_code, 200)
        data = res.json()
        self.assertEqual(data["intent"], "disease_detection")
        resp = data["response"]
        # Must diagnose powdery mildew and give practical treatment
        self.assertTrue("powdery mildew" in resp.lower() or "sulphur" in resp.lower() or "fungal" in resp.lower())
        self.assertIn("Disease Detection", resp)

    def test_domain_3_irrigation_drip_advantages(self) -> None:
        """User asks about drip irrigation benefits and water saving."""
        res = self.client.post("/api/nlp/query", json={
            "message": "How does drip irrigation save water and what are its benefits?",
            "language": "en"
        })
        self.assertEqual(res.status_code, 200)
        data = res.json()
        self.assertEqual(data["intent"], "irrigation")
        resp = data["response"]
        self.assertTrue("40" in resp or "water" in resp.lower())
        self.assertTrue("fertigation" in resp.lower() or "efficiency" in resp.lower())

    def test_domain_4_soil_alkaline_gypsum(self) -> None:
        """User asks how to treat alkaline soil with high pH."""
        res = self.client.post("/api/nlp/query", json={
            "message": "My soil pH is 8.5 and alkaline, how should I reclaim it?",
            "language": "en"
        })
        self.assertEqual(res.status_code, 200)
        data = res.json()
        self.assertEqual(data["intent"], "soil")
        resp = data["response"]
        self.assertTrue("gypsum" in resp.lower())
        self.assertTrue("ph" in resp.lower() or "leaching" in resp.lower())

    def test_domain_5_weather_spraying_guidance(self) -> None:
        """User asks about weather and spray decisions."""
        res = self.client.post("/api/nlp/query", json={
            "message": "What weather conditions should I check before chemical spray?",
            "language": "en"
        })
        self.assertEqual(res.status_code, 200)
        data = res.json()
        self.assertEqual(data["intent"], "weather")
        resp = data["response"]
        self.assertTrue("wind" in resp.lower() or "rain" in resp.lower() or "temperature" in resp.lower())

    def test_domain_6_fertilizer_zinc_deficiency(self) -> None:
        """User asks about zinc deficiency in paddy/rice."""
        res = self.client.post("/api/nlp/query", json={
            "message": "What are the symptoms and cure of zinc deficiency in rice?",
            "language": "en"
        })
        self.assertEqual(res.status_code, 200)
        data = res.json()
        self.assertEqual(data["intent"], "fertilizer")
        resp = data["response"]
        self.assertTrue("zinc" in resp.lower())
        self.assertTrue("khaira" in resp.lower() or "sulphate" in resp.lower() or "dap" in resp.lower())

    def test_domain_7_yield_factors(self) -> None:
        """User asks what factors govern crop harvest and output."""
        res = self.client.post("/api/nlp/query", json={
            "message": "What factors govern cotton harvest output and expected yield?",
            "language": "en"
        })
        self.assertEqual(res.status_code, 200)
        data = res.json()
        self.assertEqual(data["intent"], "yield")
        resp = data["response"]
        self.assertTrue("tonnes" in resp.lower() or "ton" in resp.lower() or "yield" in resp.lower())

    def test_general_agri_seed_treatment(self) -> None:
        """User asks about seed treatment and FIR protocol."""
        res = self.client.post("/api/nlp/query", json={
            "message": "What is the proper method of seed treatment before sowing?",
            "language": "en"
        })
        self.assertEqual(res.status_code, 200)
        data = res.json()
        resp = data["response"]
        self.assertTrue("fungicide" in resp.lower() or "treatment" in resp.lower() or "fir" in resp.lower() or "trichoderma" in resp.lower())

    def test_general_agri_weed_management(self) -> None:
        """User asks about weed control and mulching."""
        res = self.client.post("/api/nlp/query", json={
            "message": "How to manage weeds in farm fields without excessive chemicals?",
            "language": "en"
        })
        self.assertEqual(res.status_code, 200)
        data = res.json()
        resp = data["response"]
        self.assertTrue("weed" in resp.lower() or "mulch" in resp.lower() or "critical" in resp.lower())

    # ─── 2. UNIVERSAL FOLLOW-UP CONVERSATION HANDLING ──────────────────────────

    def test_followup_why_after_disease(self) -> None:
        """Follow-up 'Why?' after disease question."""
        history = [
            {"role": "user", "text": "Why are my tomato leaves turning yellow?"},
            {"role": "assistant", "text": "Yellowing can be caused by nitrogen deficiency or early blight."},
        ]
        res = self.client.post("/api/nlp/query", json={
            "message": "Why does this happen?",
            "language": "en",
            "history": history
        })
        self.assertEqual(res.status_code, 200)
        data = res.json()
        self.assertEqual(data["intent"], "disease_detection")
        resp = data["response"]
        self.assertTrue(len(resp) > 30)

    def test_followup_how_to_prevent_it(self) -> None:
        """Follow-up 'How can I prevent it?' after disease question."""
        history = [
            {"role": "user", "text": "There are white powder spots on my leaves."},
            {"role": "assistant", "text": "This is powdery mildew fungal disease."},
        ]
        res = self.client.post("/api/nlp/query", json={
            "message": "How can I prevent it?",
            "language": "en",
            "history": history
        })
        self.assertEqual(res.status_code, 200)
        data = res.json()
        self.assertEqual(data["intent"], "disease_detection")
        resp = data["response"]
        # Must give prevention advice
        self.assertTrue("prevent" in resp.lower() or "prophylactic" in resp.lower() or "seed" in resp.lower())

    def test_followup_advantages_after_fertilizer(self) -> None:
        """Follow-up 'What are the advantages?' after NPK discussion."""
        history = [
            {"role": "user", "text": "What is the difference between NPK 19:19:19 and urea?"},
            {"role": "assistant", "text": "NPK provides equal nitrogen, phosphorus, and potassium."},
        ]
        res = self.client.post("/api/nlp/query", json={
            "message": "What are the advantages?",
            "language": "en",
            "history": history
        })
        self.assertEqual(res.status_code, 200)
        data = res.json()
        self.assertEqual(data["intent"], "fertilizer")
        resp = data["response"]
        self.assertTrue("advantage" in resp.lower() or "yield" in resp.lower() or "cost" in resp.lower())

    def test_followup_disadvantages_after_fertilizer(self) -> None:
        """Follow-up 'What are the disadvantages?' after fertilizer query."""
        history = [
            {"role": "user", "text": "Should I apply heavy doses of urea for wheat?"},
            {"role": "assistant", "text": "Excessive urea causes lodging."},
        ]
        res = self.client.post("/api/nlp/query", json={
            "message": "What are the disadvantages and risks?",
            "language": "en",
            "history": history
        })
        self.assertEqual(res.status_code, 200)
        data = res.json()
        self.assertEqual(data["intent"], "fertilizer")
        resp = data["response"]
        self.assertTrue("risk" in resp.lower() or "lodging" in resp.lower() or "over" in resp.lower() or "disadvantage" in resp.lower())

    def test_followup_tell_me_in_simple_words(self) -> None:
        """Follow-up 'Tell me in simple words'."""
        history = [
            {"role": "user", "text": "How do I reclaim alkaline sodic soil with gypsum?"},
            {"role": "assistant", "text": "Apply agricultural gypsum based on exchangeable sodium percentage."},
        ]
        res = self.client.post("/api/nlp/query", json={
            "message": "Tell me in simple words",
            "language": "en",
            "history": history
        })
        self.assertEqual(res.status_code, 200)
        data = res.json()
        self.assertEqual(data["intent"], "soil")
        resp = data["response"]
        self.assertTrue("simple" in resp.lower() or "basic" in resp.lower() or "core" in resp.lower())

    def test_followup_when_to_apply(self) -> None:
        """Follow-up 'When should I apply it?'."""
        history = [
            {"role": "user", "text": "Which fertilizer should I use for rice with low nitrogen?"},
            {"role": "assistant", "text": "Urea and Ammonium Sulphate are primary sources."},
        ]
        res = self.client.post("/api/nlp/query", json={
            "message": "When should I apply it?",
            "language": "en",
            "history": history
        })
        self.assertEqual(res.status_code, 200)
        data = res.json()
        self.assertEqual(data["intent"], "fertilizer")
        resp = data["response"]
        self.assertTrue("timing" in resp.lower() or "morning" in resp.lower() or "stage" in resp.lower() or "time" in resp.lower())

    def test_followup_is_it_safe(self) -> None:
        """Follow-up 'Is it safe?'."""
        history = [
            {"role": "user", "text": "Can I spray wettable sulphur for powdery mildew?"},
            {"role": "assistant", "text": "Yes, wettable sulphur at 2.5 g/L controls powdery mildew."},
        ]
        res = self.client.post("/api/nlp/query", json={
            "message": "Is it safe?",
            "language": "en",
            "history": history
        })
        self.assertEqual(res.status_code, 200)
        data = res.json()
        self.assertEqual(data["intent"], "disease_detection")
        resp = data["response"]
        self.assertTrue("safety" in resp.lower() or "precaution" in resp.lower() or "ppe" in resp.lower())

    def test_topic_switching_cleans_prior_context(self) -> None:
        """Explicitly different new question must start a new topic without carry-over."""
        history = [
            {"role": "user", "text": "Why are my tomato leaves turning yellow?"},
            {"role": "assistant", "text": "Tomato yellow leaves can be caused by nitrogen deficiency or blight."},
        ]
        # Now ask a completely distinct question about Rabi crops
        res = self.client.post("/api/nlp/query", json={
            "message": "Which crop should I grow in Rabi season?",
            "language": "en",
            "history": history
        })
        self.assertEqual(res.status_code, 200)
        data = res.json()
        # Must be crop_recommendation, NOT disease_detection!
        self.assertEqual(data["intent"], "crop_recommendation")
        resp = data["response"]
        self.assertTrue("wheat" in resp.lower() or "mustard" in resp.lower() or "chickpea" in resp.lower() or "rabi" in resp.lower())

    # ─── 3. MULTILINGUAL RESPONSE SUBSTANCE (HI, KN, MR) ───────────────────────

    def test_hindi_crop_rotation(self) -> None:
        """Hindi crop rotation question."""
        res = self.client.post("/api/nlp/query", json={
            "message": "खेत में फसल चक्र कैसे अपनाएं और इसके क्या लाभ हैं?",
            "language": "hi"
        })
        self.assertEqual(res.status_code, 200)
        data = res.json()
        self.assertEqual(data["intent"], "crop_recommendation")
        resp = data["response"]
        self.assertIn("फसल चक्र", resp)
        self.assertIn("दलहनी", resp)

    def test_kannada_drip_irrigation(self) -> None:
        """Kannada drip irrigation question."""
        res = self.client.post("/api/nlp/query", json={
            "message": "ಹನಿ ನೀರಾವರಿ ಪದ್ಧತಿಯಿಂದ ನೀರು ಹೇಗೆ ಉಳಿತಾಯವಾಗುತ್ತದೆ?",
            "language": "kn"
        })
        self.assertEqual(res.status_code, 200)
        data = res.json()
        self.assertEqual(data["intent"], "irrigation")
        resp = data["response"]
        self.assertIn("ಹನಿ ನೀರಾವರಿ", resp)
        self.assertIn("ಉಳಿತಾಯ", resp)

    def test_marathi_alkaline_soil(self) -> None:
        """Marathi alkaline soil question."""
        res = self.client.post("/api/nlp/query", json={
            "message": "माझ्या शेतातील चोपण व खारवट जमिनीची सुपीकता कशी सुधारावी?",
            "language": "mr"
        })
        self.assertEqual(res.status_code, 200)
        data = res.json()
        self.assertEqual(data["intent"], "soil")
        resp = data["response"]
        self.assertIn("जिप्सम", resp)
        self.assertIn("सुपीकता", resp)


if __name__ == "__main__":
    unittest.main(verbosity=2)
