import json
from google import genai

def analyze_food_label(client, image):

    prompt = """
You are LabelLens AI, an AI-powered packaged-food label analyzer.

Analyze the provided food package image.

Extract only information that is visible or reasonably readable.
Never invent missing values.

Return ONLY valid JSON using exactly this structure:

{
    "product_name": "",
    "product_summary": "",
    
    "ingredients": [
        {
            "name": "",
            "full_form": "",
            "purpose": "",
            "category": "",
            "concern_level": "",
            "concern_reason": ""
        }
    ],

    "nutrition": [
        {
            "nutrient": "",
            "per_100g": "",
            "per_serving": ""
        }
    ],

    "allergens": [],
    "key_concerns": [],
    "positive_points": [],
    "unclear_information": []
}

Rules:

1. Extract the product name if visible.

2. Extract individual ingredients.

3. Expand INS/additive codes when reasonably identifiable.

4. Explain the general purpose of each ingredient or additive.

5. Classify ingredients using broad categories such as:
   - Preservative
   - Sweetener
   - Flavor enhancer
   - Coloring agent
   - Emulsifier
   - Thickener
   - Stabilizer
   - Oil/Fat
   - Grain
   - Protein
   - Other

6. For concern_level use ONLY:
   "Low", "Moderate", or "High".

7. Concern level is NOT a medical diagnosis.
   Base it on factors such as:
   - high added sugar
   - high sodium
   - highly processed additives
   - artificial colors
   - certain sweeteners
   - saturated/trans fats
   - common allergens

8. Give a short factual reason for concern_level.

9. Extract the nutrition table accurately.

10. Preserve "per_100g" and "per_serving" separately.

11. Identify clearly declared allergens.

12. "key_concerns" should contain only the most important
    product-level nutritional or ingredient concerns.

13. "positive_points" should contain useful nutritional or
    ingredient characteristics visible from the label.

14. If information is blurred or unreadable, add it to
    "unclear_information".

15. Do not make medical diagnoses.

16. Do not claim that a product causes or cures a disease.

17. Do not say that an ingredient is universally "safe" or "unsafe".

18. Keep explanations concise.

19. Return ONLY JSON.
"""

    response = client.models.generate_content(
        model="gemini-3.6-flash",
        contents=[
            prompt,
            image
        ]
    )

    clean_text = response.text.strip()

    if clean_text.startswith("```"):
        clean_text = clean_text.replace("```json", "")
        clean_text = clean_text.replace("```", "")
        clean_text = clean_text.strip()

    return json.loads(clean_text)