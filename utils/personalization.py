def check_food_suitability(client, data, profile):

    prompt = f"""
You are LabelLens AI.

Evaluate whether this packaged food appears suitable
for the user's stated dietary preferences and health
considerations.

IMPORTANT:
This is general food-label education, NOT medical advice.

USER PROFILE:

Age: {profile["age"]}
Diet preference: {profile["diet"]}
Known allergies: {profile["allergies"]}
Health considerations: {profile["health_considerations"]}

FOOD INFORMATION:

Product:
{data["product_name"]}

Ingredients:
{data["ingredients"]}

Nutrition:
{data["nutrition"]}

Allergens:
{data["allergens"]}

Return ONLY valid JSON:

{{
    "overall_status": "",
    "summary": "",
    "reasons": [],
    "allergy_alerts": [],
    "nutrition_alerts": [],
    "positive_points": [],
    "recommendation": ""
}}

Rules:

1. overall_status must be one of:
   "Generally Suitable"
   "Consider Limiting"
   "Needs Caution"

2. Check declared allergens against the user's allergies.

3. Consider nutrition factors such as:
   - added sugar
   - sodium
   - saturated fat
   - trans fat
   - calories
   - fiber
   - protein

4. Consider dietary preference where the ingredients
   provide enough information.

5. Do not diagnose any disease.

6. Do not claim that this food causes or cures disease.

7. Do not call any food universally safe or unsafe.

8. If the label does not provide enough information,
   clearly say so.

9. Keep the response concise.

10. Return ONLY JSON.
"""

    response = client.models.generate_content(
        model="gemini-3.6-flash",
        contents=prompt
    )

    import json

    clean_text = response.text.strip()

    if clean_text.startswith("```"):
        clean_text = clean_text.replace("```json", "")
        clean_text = clean_text.replace("```", "")
        clean_text = clean_text.strip()

    return json.loads(clean_text)