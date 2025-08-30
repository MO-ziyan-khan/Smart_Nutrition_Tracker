import streamlit as st
import google.generativeai as genai
import os
from dotenv import load_dotenv
from PIL import Image

# Load environment variables
load_dotenv()

# Configure Gemini API
genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))

# Function to get Gemini response
def get_gemini_response(input_prompt, image):
    model = genai.GenerativeModel("gemini-2.5-pro")  # ✅ updated model
    response = model.generate_content([input_prompt, image[0]])
    return response.text

# Function to process uploaded image
def input_image_setup(uploaded_file):
    if uploaded_file is not None:
        bytes_data = uploaded_file.getvalue()
        image_parts = [
            {
                "mime_type": uploaded_file.type,
                "data": bytes_data
            }
        ]
        return image_parts
    else:
        raise FileNotFoundError("No image uploaded")

# Streamlit UI
st.set_page_config(page_title="🍽️ Calories Advisor App", page_icon="🍎", layout="wide")
st.title("🍽️ Calories Advisor App")

# Upload image
uploaded_file = st.file_uploader("📤 Upload a food image", type=["jpg", "jpeg", "png"])

if uploaded_file is not None:
    image = Image.open(uploaded_file)

    # Small preview
    st.image(image, caption="Uploaded Image (Preview)", width=300)

    # Full size in expander
    with st.expander("🔍 View Full Image"):
        st.image(image, caption="Full Image", use_container_width=True)

# Submit button
submit_button = st.button("🔎 Analyze Calories")

# Enhanced Prompt
input_prompt = """
You are a certified nutrition expert. Analyze the food items shown in the image and provide TWO sections:

### 1. Quick Summary (for easy readability):
- List food items with calorie estimates (1–2 lines each).
- Show **total calories** clearly.
- Provide **macronutrient % split** (Carbs, Proteins, Sugars, Fibres, Fats, Vitamins & Minerals).
- Give a **short health verdict** (Healthy / Not healthy) with 2–3 bullet reasons.

### 2. Detailed Report (for depth):
- State assumptions about food items and serving sizes.
- Provide detailed **calorie breakdown** of each item.
- Include **nutritional analysis** (macro/micro nutrients, sodium, fibre, etc.).
- Provide a **health assessment** with reasoning (why healthy/unhealthy).
- Suggest practical **ways to make the meal healthier**.

⚠️ Format output cleanly with Markdown (### headings, **bold**, bullet points).
"""

# When button is clicked
if submit_button and uploaded_file is not None:
    image_data = input_image_setup(uploaded_file)
    response = get_gemini_response(input_prompt, image_data)

    # Try splitting into summary + detailed
    if "**Detailed Report**" in response:
        summary, detailed = response.split("**Detailed Report**", 1)
    else:
        summary, detailed = response, ""

    # Display results
    st.subheader("📊 Quick Summary")
    st.markdown(summary)

    if detailed:
        with st.expander("📑 Detailed Report"):
            st.markdown("**Detailed Report**" + detailed)
