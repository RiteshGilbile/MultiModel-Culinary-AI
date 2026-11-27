from google import genai
from google.genai import types

from app.config import GEMINI_API_KEY

client = genai.Client(api_key=GEMINI_API_KEY)

""" Text → Gemini. """

def ask_gemini(prompt):
    try:
        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=prompt
        )

        return response.text

    except Exception as e:
        raise Exception(f"AI service error: {str(e)}")

"""Analyze this food or ingredient image.  Image → Gemini → Ingredients"""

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