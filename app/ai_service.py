from google import genai
from google.genai import types

from app.config import GEMINI_API_KEY

client = genai.Client(api_key=GEMINI_API_KEY)


# Text → Gemini
def ask_gemini(prompt):
    try:
        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=prompt
        )

        return response.text

    except Exception as e:
        raise Exception(f"AI service error: {str(e)}")


# Image → Gemini → Ingredients
def analyze_food_image(image_bytes):
    prompt = """
Analyze this food or ingredient image.

Identify the visible food ingredients.

Return only a simple list of ingredients.
Do not provide a recipe.

Example:

Tomato
Onion
Potato
Capsicum
"""

    try:
        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=[
                types.Part.from_bytes(
                    data=image_bytes,
                    mime_type="image/jpeg"
                ),
                prompt
            ]
        )

        return response.text

    except Exception as e:
        raise Exception(f"Image analysis error: {str(e)}")


# Text/Image + User Preferences → Personalized Recipe
def generate_recipe_with_input(
    ingredients,
    dietary_preference,
    cuisine,
    cooking_time,
    modification,
    image_bytes=None,
    mime_type="image/jpeg"
):
    try:

        prompt = f"""
You are an AI culinary assistant.

Create a personalized recipe based on the user's input.

User-provided ingredients:
{ingredients}

Dietary preference:
{dietary_preference}

Preferred cuisine:
{cuisine}

Maximum cooking time:
{cooking_time} minutes

User's requested modification:
{modification}

If an image is provided, first identify the visible ingredients
from the image and use those ingredients when generating the recipe.

Generate a practical recipe that follows all the user's requirements.

Provide:

1. Recipe name
2. Identified/available ingredients
3. Additional ingredients required, if any
4. Cooking instructions
5. Estimated cooking time
6. Estimated nutritional information

Make sure the recipe follows the dietary preference,
cuisine preference, cooking time, and requested modification.

Important:
Nutritional values are estimates and should not be considered
medical or clinical advice.
"""

        if image_bytes:

            response = client.models.generate_content(
                model="gemini-3.5-flash-lite",
                contents=[
                    types.Part.from_bytes(
                        data=image_bytes,
                        mime_type=mime_type
                    ),
                    prompt
                ]
            )

        else:

            response = client.models.generate_content(
                model="gemini-3.5-flash-lite",
                contents=prompt
            )

        return response.text

    except Exception as e:
        raise Exception(f"Recipe generation error: {str(e)}")