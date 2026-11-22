from fastapi import FastAPI
from pydantic import BaseModel

from app.ai_service import ask_gemini


app = FastAPI(
    title="Multi-Modal Culinary & Dietary Optimization Assistant",
    description="A Generative AI application for personalized recipe generation",
    version="1.0.0"
)


class RecipeRequest(BaseModel):
    ingredients: str
    dietary_preference: str
    cuisine: str
    cooking_time: int


@app.get("/")
def home():
    return {
        "message": "Multi-Modal Culinary AI is running"
    }


@app.get("/health")
def health():
    return {
        "status": "healthy",
        "message": "API is working"
    }


@app.post("/generate-recipe")
def generate_recipe(request: RecipeRequest):

    prompt = f"""
You are an AI culinary assistant.

Create a personalized recipe using the following information:

Available ingredients:
{request.ingredients}

Dietary preference:
{request.dietary_preference}

Preferred cuisine:
{request.cuisine}

Maximum cooking time:
{request.cooking_time} minutes

Provide:
1. Recipe name
2. Ingredients
3. Cooking instructions
4. Estimated cooking time
5. Basic nutritional information

Keep the recipe practical and easy to follow.
"""

    recipe = ask_gemini(prompt)

    return {
        "recipe": recipe
    }