const form = document.getElementById("recipeForm");
const loading = document.getElementById("loading");
const result = document.getElementById("result");
const recipeOutput = document.getElementById("recipeOutput");

form.addEventListener("submit", async function (event) {
    event.preventDefault();

    loading.style.display = "block";
    result.style.display = "none";
    recipeOutput.textContent = "";

    const formData = new FormData();

    formData.append(
        "ingredients",
        document.getElementById("ingredients").value
    );

    formData.append(
        "dietary_preference",
        document.getElementById("dietary_preference").value
    );

    formData.append(
        "cuisine",
        document.getElementById("cuisine").value
    );

    formData.append(
        "cooking_time",
        document.getElementById("cooking_time").value
    );

    formData.append(
        "modification",
        document.getElementById("modification").value
    );

    const fileInput = document.getElementById("file");

    if (fileInput.files.length > 0) {
        formData.append("file", fileInput.files[0]);
    }

    try {
        const response = await fetch(
            "http://127.0.0.1:8000/generate-recipe",
            {
                method: "POST",
                body: formData
            }
        );

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.detail || "Something went wrong");
        }

        recipeOutput.textContent = data.recipe;

        result.style.display = "block";

    } catch (error) {
        recipeOutput.textContent =
            "Error: " + error.message;

        result.style.display = "block";
    }

    loading.style.display = "none";
});
