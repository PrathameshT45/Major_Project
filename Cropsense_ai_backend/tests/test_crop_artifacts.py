from __future__ import annotations

import unittest

from app.schemas.crop import CropRecommendationRequest
from app.services.crop_service import CropService


class CropArtifactTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.service = CropService()
        cls.service.load_model()
        if not cls.service.is_loaded:
            raise RuntimeError(cls.service.load_error or "Crop artifacts did not load.")

    def test_deployed_artifacts_load_and_predict_a_known_record(self) -> None:
        request = CropRecommendationRequest(
            state_names="Andaman and Nicobar Islands",
            district_names="NICOBARS",
            season_names="Kharif",
            soil_for_crop="Laterite",
            N=89,
            P=41,
            K=122,
            temperature=27.618,
            humidity=84.004,
            rainfall_mm=1626,
            crop_year=2000,
            area=1254,
        )

        prediction = self.service.predict(request)

        self.assertEqual(prediction, "Arecanut")


if __name__ == "__main__":
    unittest.main()
