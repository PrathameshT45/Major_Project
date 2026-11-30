#!/usr/bin/env python3
"""Compiles the full app/services/location_registry.py.
"""

from __future__ import annotations

import json
from pathlib import Path

BACKEND_ROOT = Path(__file__).resolve().parent.parent
OUTPUT_PATH = BACKEND_ROOT / "app" / "services" / "location_registry.py"

from scripts.build_location_registry import STATE_CENTROIDS, STATE_ALIASES

print("Builder initialized.")
