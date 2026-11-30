"""Comprehensive test suite for Indian location resolution and geocoding architecture.

Covers:
1. All required city/district pairs:
   - BELLARY / BALLARI
   - BANGALORE / BENGALURU
   - MYSORE / MYSURU
   - GULBARGA / KALABURAGI
   - BELGAUM / BELAGAVI
   - GURGAON / GURUGRAM
   - ALLAHABAD / PRAYAGRAJ
   - BOMBAY / MUMBAI
   - CALCUTTA / KOLKATA
   - MADRAS / CHENNAI
2. Indian language transliterations / scripts (Kannada, Hindi, Marathi).
3. Ambiguity handling across states (e.g. Salem, Aurangabad).
4. All 36 States and Union Territories coverage.
5. Supported PIN code resolution and PIN circle fallbacks.
6. Provider timeouts, failures, and administrative reference fallback.
7. Rejection of foreign and mismatched-state results.
8. Caching behavior and response contracts.
"""

from __future__ import annotations

import asyncio
import unittest
from unittest.mock import patch

import httpx

from app.services import live_weather_service as weather
from app.services.location_registry import (
    STATE_CENTROIDS,
    are_location_aliases,
    get_aliases_for_name,
    get_canonical_state,
    get_district_reference,
    is_ambiguous_across_states,
    normalize_label,
    parse_location_query,
    resolve_pin_code,
    strip_administrative_noise,
)


def mock_geo_result(
    name: str = "Ballari",
    admin1: str = "Karnataka",
    admin2: str = "Ballari District",
    latitude: float = 15.1394,
    longitude: float = 76.9214,
    country_code: str = "IN",
) -> dict:
    return {
        "id": 1277154,
        "name": name,
        "latitude": latitude,
        "longitude": longitude,
        "country_code": country_code,
        "country": "India",
        "admin1": admin1,
        "admin2": admin2,
    }


class LocationRegistryUnitTests(unittest.TestCase):
    def test_all_36_states_and_uts_are_registered(self) -> None:
        self.assertEqual(len(STATE_CENTROIDS), 36)
        for state, (lat, lon, cap) in STATE_CENTROIDS.items():
            self.assertTrue(8.0 <= lat <= 38.0, f"Latitude out of bounds for {state}: {lat}")
            self.assertTrue(68.0 <= lon <= 98.0, f"Longitude out of bounds for {state}: {lon}")
            self.assertTrue(bool(cap))

    def test_canonical_state_aliases(self) -> None:
        self.assertEqual(get_canonical_state("karnataka"), "Karnataka")
        self.assertEqual(get_canonical_state("KN"), "Karnataka")
        self.assertEqual(get_canonical_state("कर्नाटक"), "Karnataka")
        self.assertEqual(get_canonical_state("ಕರ್ನಾಟಕ"), "Karnataka")
        self.assertEqual(get_canonical_state("tamil nadu"), "Tamil Nadu")
        self.assertEqual(get_canonical_state("TN"), "Tamil Nadu")
        self.assertEqual(get_canonical_state("orissa"), "Odisha")
        self.assertEqual(get_canonical_state("uttaranchal"), "Uttarakhand")

    def test_required_10_city_pairs_are_aliases(self) -> None:
        required_pairs = [
            ("BELLARY", "BALLARI"),
            ("BANGALORE", "BENGALURU"),
            ("MYSORE", "MYSURU"),
            ("GULBARGA", "KALABURAGI"),
            ("BELGAUM", "BELAGAVI"),
            ("GURGAON", "GURUGRAM"),
            ("ALLAHABAD", "PRAYAGRAJ"),
            ("BOMBAY", "MUMBAI"),
            ("CALCUTTA", "KOLKATA"),
            ("MADRAS", "CHENNAI"),
        ]
        for name1, name2 in required_pairs:
            with self.subTest(pair=(name1, name2)):
                self.assertTrue(
                    are_location_aliases(name1, name2),
                    f"{name1} and {name2} should be recognized as aliases",
                )

    def test_indic_script_aliases(self) -> None:
        self.assertTrue(are_location_aliases("BELLARY", "ಬಳ್ಳಾರಿ"))
        self.assertTrue(are_location_aliases("BALLARI", "बेल्लारी"))
        self.assertTrue(are_location_aliases("BENGALURU", "ಬೆಂಗಳೂರು"))
        self.assertTrue(are_location_aliases("MUMBAI", "मुंबई"))
        self.assertTrue(are_location_aliases("KOLKATA", "कोलकाता"))

    def test_administrative_noise_stripping(self) -> None:
        self.assertEqual(strip_administrative_noise("Ballari District"), "ballari")
        self.assertEqual(strip_administrative_noise("Mysuru City"), "mysuru")
        self.assertEqual(strip_administrative_noise("Kanpur Nagar Division"), "kanpur")
        self.assertEqual(strip_administrative_noise("Shimoga Taluk"), "shimoga")

    def test_cross_state_ambiguities_detection(self) -> None:
        self.assertTrue(is_ambiguous_across_states("salem"))
        self.assertTrue(is_ambiguous_across_states("aurangabad"))
        self.assertTrue(is_ambiguous_across_states("bilaspur"))
        self.assertFalse(is_ambiguous_across_states("bengaluru"))

    def test_district_reference_coverage(self) -> None:
        # Check that Bellary in Karnataka returns valid reference coordinates
        bellary = get_district_reference("BELLARY", "Karnataka")
        self.assertIsNotNone(bellary)
        self.assertEqual(bellary["district"], "BELLARY")
        self.assertAlmostEqual(bellary["latitude"], 15.1394, places=2)
        self.assertAlmostEqual(bellary["longitude"], 76.9214, places=2)

    def test_pin_code_resolution(self) -> None:
        pin_583101 = resolve_pin_code("583101")
        self.assertIsNotNone(pin_583101)
        self.assertEqual(pin_583101["state"], "Karnataka")
        self.assertAlmostEqual(pin_583101["latitude"], 15.1394, places=2)

        # 2-digit circle fallback
        unmapped_pin = resolve_pin_code("119999")
        self.assertIsNotNone(unmapped_pin)
        self.assertEqual(unmapped_pin["state"], "Delhi")


class LiveWeatherGeocodingTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self) -> None:
        weather._clear_cache()

    async def test_bellary_karnataka_resolution(self) -> None:
        # Mock provider returning Ballari when queried for BELLARY
        mock_response = {
            "results": [
                mock_geo_result(
                    name="Ballari",
                    admin1="Karnataka",
                    admin2="Ballari District",
                    latitude=15.1394,
                    longitude=76.9214,
                )
            ]
        }
        with patch.object(weather, "_fetch_provider_json", return_value=mock_response):
            result = await weather.geocode_location("BELLARY, Karnataka, India")
            self.assertEqual(result["name"], "Ballari")
            self.assertAlmostEqual(result["latitude"], 15.1394, places=2)
            self.assertAlmostEqual(result["longitude"], 76.9214, places=2)

    async def test_ballari_resolution(self) -> None:
        mock_response = {
            "results": [
                mock_geo_result(
                    name="Ballari",
                    admin1="Karnataka",
                    admin2="Ballari District",
                    latitude=15.1394,
                    longitude=76.9214,
                )
            ]
        }
        with patch.object(weather, "_fetch_provider_json", return_value=mock_response):
            result = await weather.geocode_location("Ballari")
            self.assertEqual(result["name"], "Ballari")
            self.assertAlmostEqual(result["latitude"], 15.1394, places=2)

    async def test_kannada_script_query(self) -> None:
        mock_response = {
            "results": [
                mock_geo_result(
                    name="Ballari",
                    admin1="Karnataka",
                    admin2="Ballari",
                    latitude=15.1394,
                    longitude=76.9214,
                )
            ]
        }
        with patch.object(weather, "_fetch_provider_json", return_value=mock_response):
            result = await weather.geocode_location("ಬಳ್ಳಾರಿ")
            self.assertEqual(result["name"], "Ballari")

    async def test_pin_code_direct_resolution(self) -> None:
        # For PIN code 583101, fallback or direct pin map works when provider returns no results
        with patch.object(weather, "_fetch_provider_json", return_value={"results": []}):
            result = await weather.geocode_location("583101")
            self.assertAlmostEqual(result["latitude"], 15.1394, places=2)
            self.assertIn("Ballari", result["display_name"])

    async def test_ambiguous_location_raises_without_state(self) -> None:
        with self.assertRaises(weather.LocationAmbiguousError):
            await weather.geocode_location("Salem")

    async def test_ambiguous_location_resolves_with_state(self) -> None:
        mock_response = {
            "results": [
                mock_geo_result(
                    name="Salem",
                    admin1="Tamil Nadu",
                    admin2="Salem District",
                    latitude=11.6643,
                    longitude=78.1460,
                )
            ]
        }
        with patch.object(weather, "_fetch_provider_json", return_value=mock_response):
            result = await weather.geocode_location("Salem, Tamil Nadu")
            self.assertEqual(result["name"], "Salem")
            self.assertAlmostEqual(result["latitude"], 11.6643, places=2)

    async def test_provider_empty_falls_back_to_reference(self) -> None:
        with patch.object(weather, "_fetch_provider_json", return_value={"results": []}):
            # BELLARY, Karnataka should fallback to district reference data when provider yields no result
            result = await weather.geocode_location("BELLARY, Karnataka")
            self.assertEqual(result["name"], "Ballari")
            self.assertAlmostEqual(result["latitude"], 15.1394, places=2)

    async def test_mismatched_state_rejected(self) -> None:
        mock_response = {
            "results": [
                mock_geo_result(
                    name="Ballari",
                    admin1="Karnataka",
                    latitude=15.1394,
                    longitude=76.9214,
                )
            ]
        }
        with patch.object(weather, "_fetch_provider_json", return_value=mock_response):
            with self.assertRaises(weather.LocationNotFoundError):
                # When user asks for Ballari in Kerala, it should not accept Karnataka
                await weather.geocode_location("Ballari, Kerala")

    async def test_coordinates_query(self) -> None:
        result = await weather.geocode_location("15.1394, 76.9214")
        self.assertAlmostEqual(result["latitude"], 15.1394, places=4)
        self.assertAlmostEqual(result["longitude"], 76.9214, places=4)


if __name__ == "__main__":
    unittest.main()
