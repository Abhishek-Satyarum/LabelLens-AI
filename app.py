from utils.firebase import db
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
from utils.gemini import analyze_food_label
from utils.personalization import check_food_suitability
from utils.product_memory import (
    generate_product_code,
    save_product,
    get_product,
    search_products
)


load_dotenv()


@st.cache_resource
def get_client():
    return genai.Client(
        api_key=os.getenv("GEMINI_API_KEY")
    )


client = get_client()

st.sidebar.header("👤 My Food Profile")

user_age = st.sidebar.number_input(
    "Age",
    min_value=1,
    max_value=100,
    value=21
)
st.session_state.user_age = user_age

diet_preference = st.sidebar.selectbox(
    "Diet Preference",
    [
        "No Preference",
        "Vegetarian",
        "Vegan",
        "Eggetarian"
    ]
)
st.session_state.diet_preference = diet_preference

allergies = st.sidebar.multiselect(
    "Known Allergies",
    [
        "Milk",
        "Wheat",
        "Soy",
        "Peanuts",
        "Tree Nuts",
        "Mustard",
        "Sesame",
        "Egg"
    ]
)
st.session_state.allergies = allergies

health_preferences = st.sidebar.multiselect(
    "Health Considerations",
    [
        "Diabetes / blood sugar management",
        "Sodium-conscious",
        "Weight management",
        "Heart-healthy eating"
    ]
)
st.session_state.health_preferences = health_preferences

st.set_page_config(
    page_title="LabelLens AI",
    page_icon="🔎",
    layout="wide"
)
# ---------------- UI POLISH ----------------

st.markdown("""
<style>

    /* Main content */
    .block-container {
        padding-top: 2rem;
        padding-bottom: 3rem;
        max-width: 1200px;
    }

    /* Main title */
    h1 {
        font-size: 2.6rem !important;
        font-weight: 750 !important;
    }

    /* Section headings */
    h2, h3 {
        font-weight: 700 !important;
    }

    /* Buttons */
    .stButton > button {
        border-radius: 10px;
        font-weight: 600;
        min-height: 42px;
    }

    /* File uploader */
    [data-testid="stFileUploader"] {
        border-radius: 12px;
    }

    /* Metrics */
    [data-testid="stMetric"] {
        padding: 15px;
        border-radius: 12px;
        border: 1px solid rgba(128,128,128,0.2);
    }

    /* Alerts/info boxes */
    [data-testid="stAlert"] {
        border-radius: 10px;
    }

</style>
""", unsafe_allow_html=True)

st.title("🔎 LabelLens AI")

st.markdown(
    "### Understand packaged food before you buy."
)

st.caption(
    "AI-powered ingredient, nutrition and personalized food-label analysis."
)

st.divider()
st.subheader("🔎 Search Saved Products")

search_query = st.text_input(
    "Search by product name or product code",
    placeholder="e.g. Maggi or LBL-A7F29C31"
)

if search_query.strip():

    results = search_products(search_query)

    if results:

        st.success(
            f"{len(results)} saved product(s) found."
        )

        for code, product in results.items():

            with st.expander(
                f"🍱 {product['product_name']} — {code}"
            ):

                st.write(
                    product.get(
                        "product_summary",
                        "No summary available."
                    )
                )

                if st.button(
                    "View Full Analysis",
                    key=f"view_{code}"
                ):

                    st.session_state.food_analysis = product
                    st.rerun()

    else:

        st.info(
            "No saved product found. "
            "Try another product name or code."
        )


st.subheader("📸 Analyze a Food Label")

uploaded_file = st.file_uploader(
    "Upload the ingredient or nutrition label",
    type=["png", "jpg", "jpeg"],
    help="Use a clear image of the back of the food package."
)

if uploaded_file:

    image = Image.open(uploaded_file)

    product_name = st.text_input(
        "🍱 Enter Product Name",
        placeholder="e.g. Maggi Masala Noodles"
    )

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("📸 Food Label")

        st.image(
            image,
            width=500
        )

    with col2:
        st.subheader("🔍 Label Analysis")

        if st.button(
            "Analyze Food",
            use_container_width=True
        ):

            if not product_name.strip():
                st.warning("Please enter the product name first.")
                st.stop()

            product_code = generate_product_code(product_name)

            # 🔎 Check Firestore BEFORE using Gemini
            existing_product = get_product(product_code)

            if existing_product:

                st.success(
                    "✅ This product is already in LabelLens."
                )

                st.session_state.food_analysis = existing_product
                st.session_state.product_code = product_code

            else:

                # 🆕 New product → Gemini analysis
                with st.spinner("Understanding the food label..."):

                    try:

                        result = analyze_food_label(
                            client,
                            image
                        )

                        result["product_name"] = product_name.strip()
                        result["product_code"] = product_code

                        st.session_state.food_analysis = result

                        st.info(
                            "🆕 New product detected. "
                            "Analysis completed."
                        )

                    except Exception as e:

                        st.error(
                            "Unable to analyze this label."
                        )

                        st.caption(str(e))


if "food_analysis" in st.session_state:

    data = st.session_state.food_analysis
    if "product_code" not in st.session_state:
        st.session_state.product_code = None

    col1, col2 = st.columns([1, 2])

    with col1:

        if st.button(
            "💾 Save Product",
            use_container_width=True
        ):

            product_code = generate_product_code(
                data["product_name"]
            )

            existing_product = get_product(
                product_code
            )

            if existing_product:

                st.info(
                    f"🔎 This product is already saved.\n\n"
                    f"Product Code: **{product_code}**"
                )

                st.session_state.product_code = product_code

            else:

                save_product(
                    product_code,
                    data
                )

                st.session_state.product_code = product_code

                st.success(
                    f"✅ Product saved successfully!\n\n"
                    f"Product Code: **{product_code}**"
                )

    with col2:

        if st.session_state.product_code:

            st.info(
                f"🔑 Product Code: "
                f"**{st.session_state.product_code}**"
            )

    st.divider()

    st.header(
        f"🍱 {data['product_name'] or 'Food Product'}"
    )

    # Product summary
    st.subheader("📝 Product Overview")

    st.info(
        data["product_summary"]
    )
    col1, col2 = st.columns(2)

    with col1:

        st.subheader("⚠️ Key Concerns")

        if data["key_concerns"]:

            for concern in data["key_concerns"]:
                st.warning(concern)

        else:
            st.success("No major concerns detected.")


    with col2:

        st.subheader("✅ Positive Points")

        if data["positive_points"]:

            for point in data["positive_points"]:
                st.success(point)

        else:
            st.info("No notable positive points detected.")


    # Ingredients

    st.subheader("🧪 Ingredient Intelligence")

    for ingredient in data["ingredients"]:

        concern = ingredient["concern_level"]

        if concern == "High":
            icon = "🔴"
        elif concern == "Moderate":
            icon = "🟠"
        else:
            icon = "🟢"

        with st.expander(
            f"{icon} {ingredient['name']} — {concern}"
        ):

            col1, col2 = st.columns(2)

            with col1:
                st.markdown(
                    f"**Full Form**  \n"
                    f"{ingredient['full_form']}"
                )

            with col2:
                st.markdown(
                    f"**Category**  \n"
                    f"{ingredient['category']}"
                )

            st.markdown(
                f"**Purpose:** {ingredient['purpose']}"
            )

            if ingredient["concern_reason"]:
                st.markdown(
                    f"**Why it matters:** "
                    f"{ingredient['concern_reason']}"
                )


    # Nutrition

    st.subheader("📊 Nutrition Information")

    if data["nutrition"]:

        nutrition_df = pd.DataFrame(data["nutrition"])

        st.dataframe(
            nutrition_df,
            use_container_width=True,
            hide_index=True
        )

        # Simple visual comparison of numeric nutrition values
        chart_rows = []

        for item in data["nutrition"]:

            value = str(item.get("per_100g", ""))

            try:
                numeric_value = float(
                    value.replace("g", "")
                        .replace("mg", "")
                        .replace("kcal", "")
                        .strip()
                )

                chart_rows.append({
                    "Nutrient": item["nutrient"],
                    "Value": numeric_value
                })

            except:
                pass

        if chart_rows:

            st.markdown("#### 📈 Nutrition at a Glance")

            chart_df = pd.DataFrame(chart_rows)

            st.bar_chart(
                chart_df.set_index("Nutrient")
            )

    else:

        st.info(
            "No readable nutrition information was detected."
        )


    # Allergens

    st.subheader("⚠️ Allergens")

    if data["allergens"]:

        for allergen in data["allergens"]:
            st.warning(allergen)

    else:

        st.success(
            "No clearly declared allergens detected."
        )


    # Unclear information

    if data["unclear_information"]:

        st.subheader("🔍 Information That Needs Review")

        for item in data["unclear_information"]:

            st.info(item)

    st.divider()

    st.subheader("👤 Personalized Food Check")

    st.caption(
        "See how this product compares with the preferences "
        "you entered in your food profile."
    )

    st.caption(
        "Based on the information you entered in your food profile."
    )

    if st.button(
        "🔍 Check If This Food Suits Me",
        use_container_width=True
    ):

        profile = {
            "age": user_age,
            "diet": diet_preference,
            "allergies": allergies,
            "health_considerations": health_preferences
        }

        with st.spinner("Checking this product against your profile..."):

            try:

                suitability = check_food_suitability(
                    client,
                    data,
                    profile
                )

                st.session_state.suitability = suitability

            except Exception as e:

                st.error("Unable to generate personalized analysis.")
                st.caption(str(e))

    if "suitability" in st.session_state:

        suitability = st.session_state.suitability

        status = suitability["overall_status"]

        if status == "Generally Suitable":

            st.success(
                f"🟢 {status}"
            )

        elif status == "Consider Limiting":

            st.warning(
                f"🟠 {status}"
            )

        else:

            st.error(
                f"🔴 {status}"
            )

        st.info(
            suitability["summary"]
        )

        if suitability["allergy_alerts"]:

            st.subheader("🥜 Allergy Alerts")

            for alert in suitability["allergy_alerts"]:

                st.error(alert)

        if suitability["nutrition_alerts"]:

            st.subheader("📊 Nutrition Alerts")

            for alert in suitability["nutrition_alerts"]:

                st.warning(alert)

        if suitability["reasons"]:

            st.subheader("💡 Why?")

            for reason in suitability["reasons"]:

                st.write(
                    f"• {reason}"
                )

        if suitability["positive_points"]:

            st.subheader("✅ Positive Points")

            for point in suitability["positive_points"]:

                st.success(point)

        st.subheader("🍽️ Recommendation")

        st.write(
            suitability["recommendation"]
        )
    st.divider()

    st.caption(
        "🔎 LabelLens AI • Built by Abhishek Satyarum"
    )

    st.caption(
        "AI Builder Capstone Project • Built using Gemini + Firebase"
    )

    st.caption(
        "For educational food-label understanding only. "
        "Always consult a qualified professional for individual dietary advice."
    )