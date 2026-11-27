from click import prompt
from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from app.ai_service import (
    ask_gemini,
    analyze_food_image,
    generate_recipe_with_input
)


app = FastAPI(
    title="Multi-Modal Culinary & Dietary Optimization Assistant",
    description="A Generative AI application for personalized recipe generation",
    version="1.0.0"
)
app.mount("/frontend", StaticFiles(directory="frontend", html=True), name="frontend")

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
async def generate_recipe(
    dietary_preference: str = Form(...),
    cuisine: str = Form(...),
    cooking_time: int = Form(...),
    modification: str = Form("None"),
    ingredients: str = Form(""),
    file: UploadFile = File(None)
):
    try:
        image_bytes = None

        if file:
            image_bytes = await file.read()

        if not ingredients and not image_bytes:
            raise HTTPException(
                status_code=400,
                detail="Please provide either ingredients or an image."
            )

        
        recipe = generate_recipe_with_input(
            ingredients=ingredients,
            dietary_preference=dietary_preference,
            cuisine=cuisine,
            cooking_time=cooking_time,
            modification=modification,
            image_bytes=image_bytes,
            mime_type=file.content_type if file else "image/jpeg"
        )
    
        return {
            "recipe": recipe
        }

    except HTTPException:
        raise

    except Exception:
        raise HTTPException(
            status_code=503,
            detail="AI recipe generation service is currently unavailable."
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