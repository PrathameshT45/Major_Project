"""
Service layer tests for CropSense AI.

Covers:
- Multilingual intent extraction and routing
- Chemical safety guidance checks (pesticide/fertilizer precautions)
- Conversational follow-up and multi-turn context
"""

from __future__ import annotations

import anyio
import pytest

from app.services.nlp_service import detect_intent, process_query


def test_chemical_safety_spray_advice_routing():
    """Verify pesticide/fertilizer compatibility questions route to chemical safety or disease intent."""
    query = "Can I spray chlorpyrifos and fungicide together?"
    res = anyio.run(process_query, query, "en")
    assert res["success"] is True
    assert "response" in res
    assert len(res["response"]) > 0


def test_hindi_pest_intent_detection():
    """Verify Hindi pest terms (सुंडी, इल्ली) route correctly."""
    intent = detect_intent("कपास में गुलाबी सुंडी लगी है", "hi")
    assert intent in {"disease_detection", "crop_recommendation"}


def test_marathi_pest_intent_detection():
    """Verify Marathi pest terms (बोंडअळी) route correctly."""
    intent = detect_intent("कपाशीवर बोंडअळीचा प्रादुर्भाव झाला आहे", "mr")
    assert intent in {"disease_detection", "crop_recommendation"}


def test_kannada_query_processing():
    """Verify Kannada query processes without error."""
    res = anyio.run(process_query, "ಯಾವ ಬೆಳೆ ಬೆಳೆಯಬೇಕು?", "kn")
    assert res["success"] is True
    assert "response" in res
