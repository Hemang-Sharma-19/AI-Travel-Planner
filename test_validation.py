import unittest
from app import validate_itinerary


# Create sample valid itinerary data
def get_valid_itinerary():

    budget = {
        "accommodation_inr": 1000,
        "food_and_dining_inr": 1000,
        "intercity_transport_inr": 1000,
        "local_transport_inr": 1000,
        "activities_and_experiences_inr": 1000,
        "shopping_inr": 1000,
        "miscellaneous_inr": 1000,
        "emergency_buffer_inr": 1000,
        "total_estimated_inr": 8000
    }

    return {
        "overview": "A sample travel itinerary.",

        "days": [
            {
                "day_number": 1,
                "title": "Explore Jaipur",
                "date": "2027-01-10",
                "morning": ["Visit Hawa Mahal"],
                "afternoon": ["Visit City Palace"],
                "evening": ["Explore local markets"],
                "estimated_cost_inr": 2000
            }
        ],

        "budget_breakdown": budget,
        "notes": ["Prices are estimates."]
    }


class TestItineraryValidation(unittest.TestCase):

    def test_valid_itinerary(self):
        itinerary = get_valid_itinerary()
        self.assertIsNone(validate_itinerary(itinerary))

    def test_invalid_budget_total(self):
        itinerary = get_valid_itinerary()
        itinerary["budget_breakdown"]["total_estimated_inr"] = 5000

        self.assertIsNotNone(validate_itinerary(itinerary))

    def test_negative_daily_cost(self):
        itinerary = get_valid_itinerary()
        itinerary["days"][0]["estimated_cost_inr"] = -100

        self.assertIsNotNone(validate_itinerary(itinerary))

    def test_missing_budget_category(self):
        itinerary = get_valid_itinerary()
        del itinerary["budget_breakdown"]["shopping_inr"]

        self.assertIsNotNone(validate_itinerary(itinerary))

    def test_invalid_activity_format(self):
        itinerary = get_valid_itinerary()
        itinerary["days"][0]["morning"] = "Visit Hawa Mahal"

        self.assertIsNotNone(validate_itinerary(itinerary))


if __name__ == "__main__":
    unittest.main(verbosity=2)