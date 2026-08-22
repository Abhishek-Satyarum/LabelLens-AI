from utils.firebase import db
import streamlit as st
import os
import pandas as pd

from PIL import Image
from dotenv import load_dotenv
from google import genai


from utils.gemini import analyze_food_label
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


st.set_page_config(
    page_title="LabelLens AI",
    page_icon="🔎",
    layout="wide"
)


st.title("🔎 LabelLens AI")
st.caption(
    "Understand packaged food labels before you buy."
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


uploaded_file = st.file_uploader(
    "📸 Upload a photo of the food label",
    type=["png", "jpg", "jpeg"]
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

            with st.spinner("Understanding the food label..."):

                try:

                    result = analyze_food_label(
                        client,
                        image
                    )

                    result["product_name"] = product_name.strip()

                    st.session_state.food_analysis = result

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

            save_product(
                product_code,
                data
            )

            st.session_state.product_code = product_code

            st.success("Product saved successfully!")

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

        st.table(data["nutrition"])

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
