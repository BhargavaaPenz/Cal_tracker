import os
import requests
from dotenv import load_dotenv

load_dotenv()

NINJA_API_KEY = os.getenv("NINJA_API_KEY")
API_URL = "https://api.api-ninjas.com/v1/nutrition?query="


def get_macros(food_name: str):
    """
    Uses API Ninjas Nutrition API to get calories + macros.
    """

    headers = {"X-Api-Key": NINJA_API_KEY}

    try:
        response = requests.get(API_URL + food_name, headers=headers)
        response.raise_for_status()

        data = response.json()

        if not data:
            return {
                "calories": 0,
                "protein": 0,
                "carbs": 0,
                "fat": 0,
                "fiber": 0,
                "sugar": 0
            }

        item = data[0]

        return {
            "calories": item.get("calories", 0),
            "protein": item.get("protein_g", 0),
            "carbs": item.get("carbohydrates_total_g", 0),
            "fat": item.get("fat_total_g", 0),
            "fiber": item.get("fiber_g", 0),
            "sugar": item.get("sugar_g", 0)
        }

    except Exception as e:
        print("NUTRITION API ERROR:", e)
        return {
            "calories": 0,
            "protein": 0,
            "carbs": 0,
            "fat": 0,
            "fiber": 0,
            "sugar": 0
        }
