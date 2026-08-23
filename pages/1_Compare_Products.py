import streamlit as st
import os
import pandas as pd

from PIL import Image
from dotenv import load_dotenv
from google import genai

from utils.comparison import (
    compare_products,
    compare_products_for_user
)
from utils.product_memory import search_products
from utils.gemini import analyze_food_label


load_dotenv()


@st.cache_resource
def get_client():

    return genai.Client(
        api_key=os.getenv("GEMINI_API_KEY")
    )


client = get_client()


st.set_page_config(
    page_title="Compare Products",
    page_icon="🆚",
    layout="wide"
)
# ---------------- UI POLISH ----------------

st.markdown("""
<style>

    .block-container {
        padding-top: 2rem;
        padding-bottom: 3rem;
        max-width: 1200px;
    }

    h1 {
        font-size: 2.5rem !important;
        font-weight: 750 !important;
    }

    h2, h3 {
        font-weight: 700 !important;
    }

    .stButton > button {
        border-radius: 10px;
        font-weight: 600;
        min-height: 42px;
    }

    [data-testid="stAlert"] {
        border-radius: 10px;
    }

</style>
""", unsafe_allow_html=True)

st.title("🆚 Compare Products")

st.markdown(
    "### Make a smarter choice between two packaged foods."
)

st.caption(
    "Compare nutrition, ingredients, concerns and personalized suitability."
)

st.divider()


# --------------------------------------------------
# Comparison Mode
# --------------------------------------------------

st.subheader("🔍 Choose Your Products")

mode = st.radio(
    "Comparison method",
    [
        "☁️ Saved Products",
        "📸 Upload New Products"
    ],
    horizontal=True,
    label_visibility="collapsed"
)


# ==================================================
# SAVED PRODUCTS
# ==================================================

if mode == "☁️ Saved Products":

    products = search_products("")

    if not products:

        st.info(
            "No saved products found. "
            "Analyze and save at least two products first."
        )

        st.stop()


    product_options = {
        f"{product['product_name']} — {code}": code
        for code, product in products.items()
    }


    st.subheader("Select Products")


    col1, col2 = st.columns(2)


    with col1:

        product_a_name = st.selectbox(
            "🅰️ Product A",
            list(product_options.keys())
        )


    with col2:

        product_b_name = st.selectbox(
            "🅱️ Product B",
            list(product_options.keys())
        )


    product_a_code = product_options[
        product_a_name
    ]

    product_b_code = product_options[
        product_b_name
    ]


    if st.button(
        "🆚 Compare Products",
        use_container_width=True
    ):

        if product_a_code == product_b_code:

            st.warning(
                "Please select two different products."
            )

        else:

            product_a = products[
                product_a_code
            ]

            product_b = products[
                product_b_code
            ]

            st.session_state.compare_a = product_a
            st.session_state.compare_b = product_b

            st.rerun()


# ==================================================
# UPLOAD NEW PRODUCTS
# ==================================================

else:

    st.subheader("📸 Upload Two Food Labels")

    col1, col2 = st.columns(2)


    with col1:

        st.markdown("### 🅰️ Product A")

        name_a = st.text_input(
            "Product A Name",
            placeholder="e.g. Maggi Masala Noodles"
        )

        image_a = st.file_uploader(
            "Upload Product A Label",
            type=["png", "jpg", "jpeg"],
            key="compare_image_a"
        )


    with col2:

        st.markdown("### 🅱️ Product B")

        name_b = st.text_input(
            "Product B Name",
            placeholder="e.g. Yippee Noodles"
        )

        image_b = st.file_uploader(
            "Upload Product B Label",
            type=["png", "jpg", "jpeg"],
            key="compare_image_b"
        )


    if image_a:

        st.image(
            Image.open(image_a),
            caption="Product A",
            width=350
        )


    if image_b:

        st.image(
            Image.open(image_b),
            caption="Product B",
            width=350
        )


    if st.button(
        "🤖 Analyze & Compare",
        use_container_width=True
    ):

        if not name_a.strip() or not name_b.strip():

            st.warning(
                "Please enter both product names."
            )

            st.stop()


        if not image_a or not image_b:

            st.warning(
                "Please upload both product labels."
            )

            st.stop()


        with st.spinner(
            "Analyzing both food labels..."
        ):

            try:

                product_a = analyze_food_label(
                    client,
                    Image.open(image_a)
                )

                product_b = analyze_food_label(
                    client,
                    Image.open(image_b)
                )


                product_a["product_name"] = (
                    name_a.strip()
                )

                product_b["product_name"] = (
                    name_b.strip()
                )


                st.session_state.compare_a = (
                    product_a
                )

                st.session_state.compare_b = (
                    product_b
                )


            except Exception as e:

                st.error(
                    "Unable to analyze the products."
                )

                st.caption(str(e))


# ==================================================
# DISPLAY COMPARISON
# ==================================================

if (
    "compare_a" in st.session_state
    and
    "compare_b" in st.session_state
):

    product_a = st.session_state.compare_a
    product_b = st.session_state.compare_b


    st.divider()

    st.header("📊 Product Comparison")


    # --------------------------------------------------
    # Product Overview
    # --------------------------------------------------

    col1, col2 = st.columns(2)


    with col1:

        st.subheader(
            f"🅰️ {product_a['product_name']}"
        )

        st.info(
            product_a.get(
                "product_summary",
                "No summary available."
            )
        )


    with col2:

        st.subheader(
            f"🅱️ {product_b['product_name']}"
        )

        st.info(
            product_b.get(
                "product_summary",
                "No summary available."
            )
        )


    st.divider()


    # --------------------------------------------------
    # Nutrition Comparison
    # --------------------------------------------------

    st.subheader("📊 Nutrition Comparison")


    nutrition_a = {
        item["nutrient"]: item
        for item in product_a.get(
            "nutrition",
            []
        )
    }


    nutrition_b = {
        item["nutrient"]: item
        for item in product_b.get(
            "nutrition",
            []
        )
    }


    nutrients = sorted(
        set(nutrition_a.keys())
        |
        set(nutrition_b.keys())
    )


    comparison_rows = []


    for nutrient in nutrients:

        value_a = nutrition_a.get(
            nutrient,
            {}
        ).get(
            "per_100g",
            "Not available"
        )


        value_b = nutrition_b.get(
            nutrient,
            {}
        ).get(
            "per_100g",
            "Not available"
        )


        comparison_rows.append({

            "Nutrient": nutrient,

            product_a["product_name"]: value_a,

            product_b["product_name"]: value_b

        })


    if comparison_rows:

        comparison_df = pd.DataFrame(comparison_rows)

        st.dataframe(
            comparison_df,
            use_container_width=True,
            hide_index=True
        )

    else:

        st.info(
            "Nutrition information unavailable."
        )

    if comparison_rows:

        st.markdown("#### 📈 Nutrition at a Glance")

        chart_data = []

        for nutrient in nutrients:

            try:

                value_a = float(
                    str(
                        nutrition_a[nutrient]["per_100g"]
                    ).replace("g", "")
                    .replace("mg", "")
                    .replace("kcal", "")
                    .strip()
                )

                value_b = float(
                    str(
                        nutrition_b[nutrient]["per_100g"]
                    ).replace("g", "")
                    .replace("mg", "")
                    .replace("kcal", "")
                    .strip()
                )

                chart_data.append({
                    "Nutrient": nutrient,
                    product_a["product_name"]: value_a,
                    product_b["product_name"]: value_b
                })

            except:
                pass

        if chart_data:

            chart_df = pd.DataFrame(
                chart_data
            ).set_index("Nutrient")

            st.bar_chart(
                chart_df
            )

    st.divider()


    # --------------------------------------------------
    # Concerns
    # --------------------------------------------------

    st.subheader("⚠️ Key Concerns")


    col1, col2 = st.columns(2)


    with col1:

        st.markdown(
            f"### {product_a['product_name']}"
        )

        concerns_a = product_a.get(
            "key_concerns",
            []
        )


        if concerns_a:

            for concern in concerns_a:

                st.warning(
                    concern
                )

        else:

            st.success(
                "No major concerns detected."
            )


    with col2:

        st.markdown(
            f"### {product_b['product_name']}"
        )

        concerns_b = product_b.get(
            "key_concerns",
            []
        )


        if concerns_b:

            for concern in concerns_b:

                st.warning(
                    concern
                )

        else:

            st.success(
                "No major concerns detected."
            )


    st.divider()


    # --------------------------------------------------
    # Positive Points
    # --------------------------------------------------

    st.subheader("✅ Positive Points")


    col1, col2 = st.columns(2)


    with col1:

        st.markdown(
            f"### {product_a['product_name']}"
        )

        for point in product_a.get(
            "positive_points",
            []
        ):

            st.success(point)


    with col2:

        st.markdown(
            f"### {product_b['product_name']}"
        )

        for point in product_b.get(
            "positive_points",
            []
        ):

            st.success(point)


    st.divider()


    # --------------------------------------------------
    # Allergens
    # --------------------------------------------------

    st.subheader("⚠️ Declared Allergens")


    col1, col2 = st.columns(2)


    with col1:

        st.markdown(
            f"### {product_a['product_name']}"
        )

        allergens_a = product_a.get(
            "allergens",
            []
        )


        if allergens_a:

            for allergen in allergens_a:

                st.error(allergen)

        else:

            st.success(
                "No clearly declared allergens detected."
            )


    with col2:

        st.markdown(
            f"### {product_b['product_name']}"
        )

        allergens_b = product_b.get(
            "allergens",
            []
        )


        if allergens_b:

            for allergen in allergens_b:

                st.error(allergen)

        else:

            st.success(
                "No clearly declared allergens detected."
            )

    st.divider()

    st.subheader("🏆 AI Comparison")

    st.caption(
        "Let LabelLens analyze the available label information "
        "and identify the better option."
    )

    if st.button(
        "🏆 Find Better Option",
        use_container_width=True
    ):

        with st.spinner(
            "Comparing both products..."
        ):

            try:

                comparison = compare_products(
                    client,
                    product_a,
                    product_b
                )

                st.session_state.comparison_result = comparison

            except Exception as e:

                st.error(
                    "Unable to compare the products."
                )

                st.caption(str(e))


    if "comparison_result" in st.session_state:

        comparison = st.session_state.comparison_result

        better = comparison["better_option"]

        if better == "Product A":

            st.success(
                f"🏆 Better Option: "
                f"{product_a['product_name']}"
            )

        elif better == "Product B":

            st.success(
                f"🏆 Better Option: "
                f"{product_b['product_name']}"
            )

        else:

            st.info(
                "⚖️ Similar / No Clear Winner"
            )

        st.markdown(
            f"**Why?** {comparison['reason']}"
        )

        if comparison["comparison_points"]:

            st.subheader("🔍 Key Comparison Points")

            for point in comparison["comparison_points"]:

                st.write(
                    f"• {point}"
                )

        st.caption(
            comparison["important_note"]
        )

    st.divider()

    st.subheader("👤 Better Option For Me")

    st.caption(
        "This comparison considers the food profile you entered "
        "on the LabelLens dashboard."
    )   

    if st.button(
        "👤 Find What Suits Me Better",
        use_container_width=True
    ):

        profile = {
            "age": st.session_state.get(
                "user_age",
                21
            ),
            "diet": st.session_state.get(
                "diet_preference",
                "No Preference"
            ),
            "allergies": st.session_state.get(
                "allergies",
                []
            ),
            "health_considerations": st.session_state.get(
                "health_preferences",
                []
            )
        }

        with st.spinner(
            "Checking both products against your profile..."
        ):

            try:

                personalized = compare_products_for_user(
                    client,
                    product_a,
                    product_b,
                    profile
                )

                st.session_state.personalized_comparison = (
                    personalized
                )

            except Exception as e:

                st.error(
                    "Unable to generate personalized comparison."
                )

                st.caption(str(e))


    if "personalized_comparison" in st.session_state:

        result = st.session_state.personalized_comparison

        better = result["better_option"]

        if better == "Product A":

            st.success(
                f"👤 Better For You: "
                f"{product_a['product_name']}"
            )

        elif better == "Product B":

            st.success(
                f"👤 Better For You: "
                f"{product_b['product_name']}"
            )

        else:

            st.info(
                "⚖️ No clear personalized winner."
            )

        st.info(
            result["summary"]
        )

        if result["reasons"]:

            st.subheader("💡 Why?")

            for reason in result["reasons"]:

                st.write(
                    f"• {reason}"
                )

        if result["allergy_alerts"]:

            st.subheader("🥜 Allergy Alerts")

            for alert in result["allergy_alerts"]:

                st.error(alert)

        if result["nutrition_alerts"]:

            st.subheader("📊 Nutrition Alerts")

            for alert in result["nutrition_alerts"]:

                st.warning(alert)

        st.caption(
            result["important_note"]
        )
    st.divider()

    st.caption(
        "🔎 LabelLens AI • Built by Abhishek Satyarum"
    )

    st.caption(
        "AI-powered food-label comparison using Gemini + Firebase."
    )

    st.caption(
        "For educational food-label understanding only. "
        "Always consult a qualified professional for individual dietary advice."
    )