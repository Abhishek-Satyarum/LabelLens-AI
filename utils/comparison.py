import json


def compare_products(client, product_a, product_b):

    prompt = f"""
You are LabelLens AI.

Compare these two packaged food products using ONLY
the information provided.

PRODUCT A:
{product_a}

PRODUCT B:
{product_b}

Return ONLY valid JSON:

{{
    "better_option": "",
    "reason": "",
    "comparison_points": [],
    "important_note": ""
}}

Rules:

1. better_option must be either:
   - Product A
   - Product B
   - Similar / No Clear Winner

2. Compare factors such as:
   - calories
   - sugar
   - sodium
   - saturated fat
   - trans fat
   - protein
   - fiber
   - ingredient concerns
   - allergens
   - positive nutritional characteristics

3. Do not call a product universally healthy or unhealthy.

4. Do not make medical diagnoses.

5. If the available information is insufficient,
   choose "Similar / No Clear Winner".

6. Give a short factual explanation.

7. Return ONLY JSON.
"""

    response = client.models.generate_content(
        model="gemini-3.6-flash",
        contents=prompt
    )

    clean_text = response.text.strip()

    if clean_text.startswith("```"):
        clean_text = clean_text.replace("```json", "")
        clean_text = clean_text.replace("```", "")
        clean_text = clean_text.strip()

    return json.loads(clean_text)


def compare_products_for_user(
    client,
    product_a,
    product_b,
    profile
):

    prompt = f"""
You are LabelLens AI.

Compare two packaged food products for a specific user.

This is general food-label education,
NOT medical advice.

USER PROFILE:

Age:
{profile["age"]}

Diet preference:
{profile["diet"]}

Known allergies:
{profile["allergies"]}

Health considerations:
{profile["health_considerations"]}


PRODUCT A:

{product_a}


PRODUCT B:

{product_b}


Return ONLY valid JSON:

{{
    "better_option": "",
    "summary": "",
    "reasons": [],
    "allergy_alerts": [],
    "nutrition_alerts": [],
    "important_note": ""
}}

Rules:

1. better_option must be:
   - Product A
   - Product B
   - Similar / No Clear Winner

2. Check declared allergens against the user's allergies.

3. Consider the user's stated dietary preference.

4. Consider relevant nutrition factors such as:
   - sugar
   - sodium
   - saturated fat
   - trans fat
   - calories
   - fiber
   - protein

5. Do not diagnose diseases.

6. Do not claim that a food causes or cures disease.

7. Do not call any food universally safe or unsafe.

8. If information is insufficient, clearly say so.

9. Keep the response concise.

10. Return ONLY JSON.
"""

    response = client.models.generate_content(
        model="gemini-3.6-flash",
        contents=prompt
    )

    clean_text = response.text.strip()

    if clean_text.startswith("```"):
        clean_text = clean_text.replace("```json", "")
        clean_text = clean_text.replace("```", "")
        clean_text = clean_text.strip()

    return json.loads(clean_text)

