from click import prompt
from fastapi import FastAPI, UploadFile, File, HTTPException
from pydantic import BaseModel, Field

from app.ai_service import ask_gemini, analyze_food_image


app = FastAPI(
    title="Multi-Modal Culinary & Dietary Optimization Assistant",
    description="A Generative AI application for personalized recipe generation",
    version="1.0.0"
)

class RecipeRequest(BaseModel):
    ingredients: str = Field(..., min_length=2)
    dietary_preference: str = Field(..., min_length=2)
    cuisine: str = Field(..., min_length=2)
    cooking_time: int = Field(..., gt=0, le=300)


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

    try:
        recipe = ask_gemini(prompt)

        return {
            "recipe": recipe
        }

    except Exception as e:
        raise HTTPException(
            status_code=503,
            detail="AI service is currently unavailable. Please try again later."
        )
        
class ModifyRecipeRequest(BaseModel):
    recipe: str = Field(..., min_length=2)
    modification: str = Field(..., min_length=2)


@app.post("/modify-recipe")
def modify_recipe(request: ModifyRecipeRequest):

    prompt = f"""
You are an AI culinary assistant.

Here is the existing recipe:

{request.recipe}

The user wants the following modification:

{request.modification}

Modify the recipe according to the user's request.

Provide:
1. Modified recipe name
2. Updated ingredients
3. Updated cooking instructions
4. Estimated cooking time
5. Estimated nutritional information

Keep the recipe practical and easy to follow.
"""

    try:
        modified_recipe = ask_gemini(prompt)

        return {
            "modified_recipe": modified_recipe
        }
    except Exception:
        raise HTTPException(
            status_code=503,
            detail="AI service is currently unavailable. Please try again later."
        )
    
@app.post("/analyze-image")
async def analyze_image(file: UploadFile = File(...)):

    try:
        image_bytes = await file.read()

        ingredients = analyze_food_image(image_bytes)

        return {
            "filename": file.filename,
            "ingredients": ingredients
        }

    except Exception:
        raise HTTPException(
            status_code=503,
            detail="AI image analysis service is currently unavailable."
        )
    
class NutritionRequest(BaseModel):
    recipe: str = Field(..., min_length=2)


@app.post("/nutrition-analysis")
def nutrition_analysis(request: NutritionRequest):

    prompt = f"""
You are an AI culinary nutrition assistant.

Analyze the following recipe:

{request.recipe}

Provide an estimated nutritional analysis.

Include:

1. Calories
2. Protein
3. Carbohydrates
4. Fat
5. Fiber

Present the information clearly.

Important:
These are estimates based on the ingredients provided and
should not be considered medical or clinical advice.
"""

    try:
        nutrition = ask_gemini(prompt)

        return {
            "nutrition": nutrition
        }
    except Exception:
        raise HTTPException(
            status_code=503,
            detail="AI service is currently unavailable. Please try again later."
        )