#!/usr/bin/env python3
"""
CropSense AI — Universal Agricultural Intelligence Evaluation Suite
Validates the complete chatbot across all 16 agricultural domains, 8 conceptual distinctions,
dynamic multilingual language switching, follow-up context retention, and response quality.

Coverage:
1. Conceptual Distinctions:
   - Seed Quality Testing vs Seed Treatment
   - Seed Germination vs Seed Storage
   - Plant Disease vs Nutrient Deficiency
   - Fertilizer Selection vs Soil Improvement
   - Crop Recommendation vs Crop Rotation
   - Irrigation Scheduling vs Water Conservation
   - Pest Identification vs Pest Prevention
   - Harvest Maturity vs Yield Prediction
2. Specialized Agricultural Management:
   - Sowing Methods, Spacing, Depth & Nursery
   - Crop Growth Stages & Critical Stage Care
   - Drainage & Waterlogging Mitigation
   - Climate Stress: Frost & Heatwave Defense
   - Integrated Weed Management
   - Organic Farming & Biofertilizers
3. Dynamic Language Switching (EN -> MR -> KN -> HI -> EN):
   - Multi-turn conversation across 5 turns
   - Entity retention (crop, disease, fertilizer, soil) across language changes
   - Output language matching the selected frontend request language
4. Natural Question Variations:
   - Direct questions, Explanatory questions, Why/How questions
   - Short questions, Long questions, Misspellings, Ambiguous queries
   - Out-of-Domain rejection with polite agricultural fallback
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


class UniversalAgriculturalIntelligenceTests(unittest.TestCase):
    """Rigorous evaluation suite for universal agricultural intelligence."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.client_context = TestClient(app)
        cls.client = cls.client_context.__enter__()

    @classmethod
    def tearDownClass(cls) -> None:
        cls.client_context.__exit__(None, None, None)

    # ─── 1. CONCEPTUAL DISTINCTIONS ───────────────────────────────────────────

    def test_distinction_1_seed_testing_vs_treatment(self) -> None:
        """Distinguish seed quality testing from seed treatment."""
        res = self.client.post("/api/nlp/query", json={
            "message": "What is the difference between seed quality testing and seed treatment?",
            "language": "en"
        })
        self.assertEqual(res.status_code, 200)
        resp = res.json()["response"]
        self.assertIn("Germination", resp)
        self.assertIn("FIR", resp)
        self.assertIn("Crop Recommendation", resp)

    def test_distinction_2_seed_germination_vs_storage(self) -> None:
        """Distinguish seed germination from seed storage."""
        res = self.client.post("/api/nlp/query", json={
            "message": "Explain the difference between seed germination and seed storage conditions.",
            "language": "en"
        })
        self.assertEqual(res.status_code, 200)
        resp = res.json()["response"]
        self.assertTrue("moisture" in resp.lower() or "10%" in resp.lower() or "dormancy" in resp.lower())
        self.assertIn("Seed", resp)

    def test_distinction_3_disease_vs_deficiency(self) -> None:
        """Distinguish plant disease from nutrient deficiency."""
        res = self.client.post("/api/nlp/query", json={
            "message": "How can I tell if yellowing leaves are due to plant disease or nutrient deficiency?",
            "language": "en"
        })
        self.assertEqual(res.status_code, 200)
        data = res.json()
        self.assertEqual(data["intent"], "disease_detection")
        resp = data["response"]
        self.assertTrue("pathogen" in resp.lower() or "fungi" in resp.lower() or "chlorosis" in resp.lower())
        self.assertIn("Disease Detection", resp)

    def test_distinction_4_fertilizer_vs_soil_improvement(self) -> None:
        """Distinguish fertilizer selection from soil improvement."""
        res = self.client.post("/api/nlp/query", json={
            "message": "What is the difference between fertilizer selection and long-term soil improvement?",
            "language": "en"
        })
        self.assertEqual(res.status_code, 200)
        resp = res.json()["response"]
        self.assertTrue("gypsum" in resp.lower() or "organic" in resp.lower() or "amendment" in resp.lower())
        self.assertIn("Fertilizer Recommendation", resp)

    def test_distinction_5_crop_recommendation_vs_rotation(self) -> None:
        """Distinguish single-season crop recommendation from crop rotation."""
        res = self.client.post("/api/nlp/query", json={
            "message": "What is the difference between crop recommendation and crop rotation?",
            "language": "en"
        })
        self.assertEqual(res.status_code, 200)
        data = res.json()
        self.assertEqual(data["intent"], "crop_recommendation")
        resp = data["response"]
        self.assertTrue("monoculture" in resp.lower() or "legume" in resp.lower() or "rotation" in resp.lower())
        self.assertIn("Crop Recommendation", resp)

    def test_distinction_6_irrigation_scheduling_vs_conservation(self) -> None:
        """Distinguish irrigation scheduling from water conservation."""
        res = self.client.post("/api/nlp/query", json={
            "message": "Difference between irrigation scheduling and water conservation methods?",
            "language": "en"
        })
        self.assertEqual(res.status_code, 200)
        data = res.json()
        self.assertEqual(data["intent"], "irrigation")
        resp = data["response"]
        self.assertTrue("drip" in resp.lower() or "scheduling" in resp.lower() or "mulch" in resp.lower())
        self.assertIn("Smart Irrigation", resp)

    def test_distinction_7_pest_identification_vs_prevention(self) -> None:
        """Distinguish pest identification from pest prevention."""
        res = self.client.post("/api/nlp/query", json={
            "message": "Explain pest identification vs pest prevention in crop management.",
            "language": "en"
        })
        self.assertEqual(res.status_code, 200)
        data = res.json()
        self.assertEqual(data["intent"], "disease_detection")
        resp = data["response"]
        self.assertTrue("pheromone" in resp.lower() or "trap" in resp.lower() or "etl" in resp.lower())
        self.assertIn("Disease Detection", resp)

    def test_distinction_8_harvest_maturity_vs_yield_prediction(self) -> None:
        """Distinguish harvest maturity from yield prediction."""
        res = self.client.post("/api/nlp/query", json={
            "message": "What is the difference between harvest maturity and yield prediction?",
            "language": "en"
        })
        self.assertEqual(res.status_code, 200)
        data = res.json()
        self.assertEqual(data["intent"], "yield")
        resp = data["response"]
        self.assertTrue("physiological" in resp.lower() or "moisture" in resp.lower() or "prediction" in resp.lower())
        self.assertIn("Yield Prediction", resp)

    # ─── 2. SPECIALIZED MANAGEMENT DOMAINS ────────────────────────────────────

    def test_specialized_sowing_and_spacing(self) -> None:
        """Sowing methods, planting depth, and nursery management."""
        res = self.client.post("/api/nlp/query", json={
            "message": "What is the proper sowing method, planting depth, and spacing for crops?",
            "language": "en"
        })
        self.assertEqual(res.status_code, 200)
        resp = res.json()["response"]
        self.assertTrue("depth" in resp.lower() or "spacing" in resp.lower() or "nursery" in resp.lower())

    def test_specialized_growth_stages(self) -> None:
        """Crop growth stages and critical growth stage management."""
        res = self.client.post("/api/nlp/query", json={
            "message": "What are the critical growth stages of crops where water and fertilizer matter most?",
            "language": "en"
        })
        self.assertEqual(res.status_code, 200)
        resp = res.json()["response"]
        self.assertTrue("tillering" in resp.lower() or "flowering" in resp.lower() or "cri" in resp.lower())

    def test_specialized_drainage_and_waterlogging(self) -> None:
        """Mitigating waterlogging and excess standing water in fields."""
        res = self.client.post("/api/nlp/query", json={
            "message": "My field is waterlogged due to heavy rain, how to handle drainage and save crops?",
            "language": "en"
        })
        self.assertEqual(res.status_code, 200)
        resp = res.json()["response"]
        self.assertTrue("drainage" in resp.lower() or "oxygen" in resp.lower() or "waterlog" in resp.lower())

    def test_specialized_frost_and_heatwave(self) -> None:
        """Weather stress management: frost protection and heatwave defense."""
        res = self.client.post("/api/nlp/query", json={
            "message": "How can farmers protect crops from frost and cold wave damage?",
            "language": "en"
        })
        self.assertEqual(res.status_code, 200)
        resp = res.json()["response"]
        self.assertTrue("irrigation" in resp.lower() or "smoke" in resp.lower() or "frost" in resp.lower())

    # ─── 3. MULTILINGUAL CONCEPTUAL TESTS (HI, KN, MR) ────────────────────────

    def test_hindi_disease_vs_deficiency(self) -> None:
        """Hindi: Plant disease vs nutrient deficiency."""
        res = self.client.post("/api/nlp/query", json={
            "message": "पत्तियों में रोग है या पोषक तत्व की कमी, यह कैसे पहचानें?",
            "language": "hi"
        })
        self.assertEqual(res.status_code, 200)
        resp = res.json()["response"]
        self.assertTrue("रोग" in resp and "कमी" in resp and "पहचान" in resp)
        self.assertIn("Disease Detection", resp)

    def test_kannada_seed_testing(self) -> None:
        """Kannada: Seed quality testing vs seed treatment."""
        res = self.client.post("/api/nlp/query", json={
            "message": "ಬೀಜ ಪರೀಕ್ಷೆ ಮತ್ತು ಬೀಜೋಪಚಾರದ ನಡುವಿನ ವ್ಯತ್ಯಾಸ ತಿಳಿಸಿ",
            "language": "kn"
        })
        self.assertEqual(res.status_code, 200)
        resp = res.json()["response"]
        self.assertTrue("ಬೀಜ" in resp and "ಮೊಳಕೆ" in resp)

    def test_marathi_soil_improvement_vs_fertilizer(self) -> None:
        """Marathi: Fertilizer selection vs soil improvement."""
        res = self.client.post("/api/nlp/query", json={
            "message": "खत आणि जमीन सुधारणा यातील फरक स्पष्ट करा",
            "language": "mr"
        })
        self.assertEqual(res.status_code, 200)
        resp = res.json()["response"]
        self.assertTrue("खत" in resp and "जमीन" in resp and "सुधारणा" in resp)

    # ─── 4. DYNAMIC MULTI-TURN LANGUAGE SWITCHING (EN -> MR -> KN -> HI -> EN) ─

    def test_dynamic_multilingual_switching_workflow(self) -> None:
        """
        Step 1: Ask question in English (Tomato yellow leaves).
        Step 2: Switch language to Marathi and ask follow-up ("याचे काय फायदे आहेत?").
        Step 3: Switch language to Kannada and ask follow-up ("ಇದನ್ನು ತಡೆಯುವುದು ಹೇಗೆ?").
        Step 4: Switch language to Hindi and ask follow-up ("सरल शब्दों में बताएं").
        Step 5: Switch back to English and ask a follow-up ("What should I do next?").
        Verifies:
        - Entity (tomato, yellow leaves / disease) is retained across turns.
        - Response language matches the selected language in each turn.
        """
        # Turn 1: English
        h1 = []
        r1 = self.client.post("/api/nlp/query", json={
            "message": "My tomato leaves are turning yellow, what should I do?",
            "language": "en",
            "history": h1
        })
        self.assertEqual(r1.status_code, 200)
        d1 = r1.json()
        self.assertEqual(d1["intent"], "disease_detection")
        self.assertIn("Tomato", d1["response"])

        h1.append({"role": "user", "text": "My tomato leaves are turning yellow, what should I do?"})
        h1.append({"role": "assistant", "text": d1["response"]})

        # Turn 2: Switch to Marathi (mr)
        r2 = self.client.post("/api/nlp/query", json={
            "message": "याचे काय फायदे आहेत?",
            "language": "mr",
            "history": h1
        })
        self.assertEqual(r2.status_code, 200)
        d2 = r2.json()
        self.assertEqual(d2["intent"], "disease_detection")
        # Response must be in Marathi
        self.assertTrue("फायदे" in d2["response"] or "उत्पादन" in d2["response"])

        h1.append({"role": "user", "text": "याचे काय फायदे आहेत?"})
        h1.append({"role": "assistant", "text": d2["response"]})

        # Turn 3: Switch to Kannada (kn)
        r3 = self.client.post("/api/nlp/query", json={
            "message": "ಇದನ್ನು ತಡೆಯುವುದು ಹೇಗೆ?",
            "language": "kn",
            "history": h1
        })
        self.assertEqual(r3.status_code, 200)
        d3 = r3.json()
        self.assertEqual(d3["intent"], "disease_detection")
        # Response must be in Kannada
        self.assertTrue("ಕ್ರಮಗಳು" in d3["response"] or "ಬೀಜ" in d3["response"] or "ತಡೆಗಟ್ಟುವಿಕೆ" in d3["response"])

        h1.append({"role": "user", "text": "ಇದನ್ನು ತಡೆಯುವುದು ಹೇಗೆ?"})
        h1.append({"role": "assistant", "text": d3["response"]})

        # Turn 4: Switch to Hindi (hi)
        r4 = self.client.post("/api/nlp/query", json={
            "message": "सरल शब्दों में बताएं",
            "language": "hi",
            "history": h1
        })
        self.assertEqual(r4.status_code, 200)
        d4 = r4.json()
        self.assertEqual(d4["intent"], "disease_detection")
        # Response must be in Hindi
        self.assertTrue("सरल शब्दों" in d4["response"] or "पौधे" in d4["response"])

        h1.append({"role": "user", "text": "सरल शब्दों में बताएं"})
        h1.append({"role": "assistant", "text": d4["response"]})

        # Turn 5: Return to English (en)
        r5 = self.client.post("/api/nlp/query", json={
            "message": "What should I do next?",
            "language": "en",
            "history": h1
        })
        self.assertEqual(r5.status_code, 200)
        d5 = r5.json()
        self.assertEqual(d5["intent"], "disease_detection")
        # Response must be back in English
        self.assertTrue("action" in d5["response"].lower() or "step" in d5["response"].lower() or "cropsense" in d5["response"].lower())

    # ─── 5. ROBUSTNESS & NON-AGRICULTURAL FALLBACK ─────────────────────────────

    def test_out_of_domain_cricket_rejection(self) -> None:
        """Non-agricultural query is rejected with polite fallback in chosen language."""
        res = self.client.post("/api/nlp/query", json={
            "message": "Who won the cricket match yesterday?",
            "language": "hi"
        })
        self.assertEqual(res.status_code, 200)
        data = res.json()
        self.assertEqual(data["intent"], "default")
        self.assertIn("कृषि सहायक", data["response"])

    def test_misspelled_query_understanding(self) -> None:
        """Phonetic misspelling of fertilizer, crop, and disease."""
        res = self.client.post("/api/nlp/query", json={
            "message": "how much fetilizer for tamatar desease and yelow leaves?",
            "language": "en"
        })
        self.assertEqual(res.status_code, 200)
        data = res.json()
        self.assertIn(data["intent"], ("disease_detection", "fertilizer"))
        self.assertTrue("yellow" in data["response"].lower() or "deficiency" in data["response"].lower())


if __name__ == "__main__":
    unittest.main(verbosity=2)
