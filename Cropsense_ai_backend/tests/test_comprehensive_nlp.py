#!/usr/bin/env python3
"""Standard test runner entrypoint for comprehensive NLP tests."""

import sys
from pathlib import Path

BACKEND_ROOT = Path(__file__).resolve().parent.parent
if str(BACKEND_ROOT) not in sys.path:
    sys.path.insert(0, str(BACKEND_ROOT))

from scripts.test_comprehensive_nlp import (
    ComprehensiveNlpIntentAndResponseTests,
    ComprehensiveConversationalContextTests,
    ComprehensiveEndpointIntegrationTests,
)
import unittest

if __name__ == "__main__":
    unittest.main(verbosity=2)
