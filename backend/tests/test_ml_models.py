"""Tests for ML models."""
import pytest
from ml.models import food_scanner, crop_yield, diet_generator, nlp


class TestFoodScanner:

    def test_predict_with_dict(self):
        """Test food scanner prediction with dict."""
        payload = {
            "detected_items": [
                {"label": "tomato", "confidence": 0.9},
                {"label": "rice", "confidence": 0.85},
            ]
        }
        result = food_scanner.predict(payload)

        assert len(result) == 2
        assert result[0]["label"] == "tomato"
        assert result[0]["confidence"] == 0.9
        assert "nutrition" in result[0]
        assert result[0]["nutrition"]["cal"] == 18

    def test_predict_with_bytes(self):
        """Test food scanner prediction with image bytes."""
        result = food_scanner.predict(b"fake image data")

        assert len(result) > 0
        assert "label" in result[0]
        assert "confidence" in result[0]
        assert "nutrition" in result[0]


class TestCropYield:

    def test_predict_karnataka_rice(self):
        """Test crop yield prediction."""
        features = {
            "location": "Karnataka",
            "crop": "rice",
            "rainfall": 1500
        }
        result = crop_yield.predict(features)

        assert "yield_estimate" in result
        assert result["unit"] == "kg/ha"
        assert "confidence" in result
        assert result["yield_estimate"] > 0

    def test_predict_different_crops(self):
        """Test predictions for different crops."""
        crops = ["wheat", "corn", "potato"]
        for crop in crops:
            features = {"location": "default", "crop": crop}
            result = crop_yield.predict(features)
            assert result["yield_estimate"] > 0


class TestDietGenerator:

    def test_generate_diet_plan(self):
        """Test diet plan generation."""
        profile = {
            "age": 25,
            "weight": 70,
            "height": 175,
            "activity_level": "moderate"
        }
        food_items = [
            {"label": "chicken", "confidence": 0.9},
            {"label": "rice", "confidence": 0.85},
        ]
        constraints = {
            "goal": "weight_loss",
            "calories_per_day": 1500,
            "allergies": [],
        }

        result = diet_generator.generate(profile, food_items, constraints)

        assert "summary" in result
        assert "meals" in result
        assert len(result["meals"]) == 3
        assert "daily_calories" in result
        assert result["daily_calories"] > 0


class TestNLP:

    def test_summarize(self):
        """Test research summarization."""
        text = """
        This is the first sentence about agriculture.
        The second sentence discusses crop yields.
        The third sentence talks about soil quality.
        The fourth sentence is about water management.
        """

        result = nlp.summarize(text)

        assert "summary" in result
        assert "highlights" in result
        assert len(result["summary"]) > 0
        assert isinstance(result["highlights"], list)
