import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import streamlit as st
import os, json
from src.agent import process_file_pipeline
from PIL import Image

st.set_page_config(page_title="Document Extraction Agent", layout="wide")
st.title("📄 Document Extraction Agent")
st.markdown(
    "Upload a PDF or image document, and the agent will extract fields, compute confidence, "
    "and provide a downloadable JSON output."
)

# --- Sidebar Options ---
st.sidebar.header("Settings")
use_llm = st.sidebar.checkbox("Use LLM for extraction", value=True)
custom_fields = st.sidebar.text_input(
    "Optional: comma-separated fields to extract", value=""
)
show_page_previews = st.sidebar.checkbox("Show page previews (if available)", value=True)

# --- Upload File ---
uploaded_file = st.file_uploader("Upload PDF or Image", type=["pdf", "png", "jpg", "jpeg"])

# --- API Key Check ---
if "OPENAI_API_KEY" not in os.environ:
    st.warning("⚠️ Set OPENAI_API_KEY in your environment or Streamlit Secrets")

# --- Process File ---
if uploaded_file:
    with st.spinner("Processing document..."):
        temp_path = f"temp_{uploaded_file.name}"
        with open(temp_path, "wb") as f:
            f.write(uploaded_file.getbuffer())

        # Run pipeline
        result = process_file_pipeline(temp_path, use_llm=use_llm)

        os.remove(temp_path)

    # --- Display Document Type ---
    st.subheader("📌 Detected Document Type")
    st.success(result.get("doc_type", "Unknown"))

    # --- Overall Confidence ---
    st.subheader("📊 Overall Confidence")
    overall_conf = result.get("overall_confidence", 0)
    st.progress(min(max(overall_conf, 0), 1))

    # --- Field-by-Field Extraction ---
    st.subheader("🔍 Extracted Fields & Confidence")
    for f in result.get("fields", []):
        col1, col2 = st.columns([3, 1])
        with col1:
            failed = f.get("name") in result.get("qa", {}).get("failed_rules", [])
            if failed:
                st.warning(f'**{f["name"]}**: {f["value"]} (Failed Validation)')
            else:
                st.write(f'**{f["name"]}**: {f["value"]}')
        with col2:
            conf = f.get("confidence", 0)
            st.progress(min(max(conf, 0), 1))

    # --- JSON Output & Download ---
    st.subheader("💾 JSON Output")
    json_data = json.dumps(result, indent=2)
    st.code(json_data, language="json")
    st.download_button(
        label="Download JSON",
        data=json_data,
        file_name="extraction.json",
        mime="application/json"
    )

    # --- Optional Page Previews ---
    if show_page_previews and "page_images" in result:
        st.subheader("🖼 Page Previews")
        for i, img in enumerate(result["page_images"]):
            if isinstance(img, Image.Image):
                st.image(img, caption=f"Page {i+1}", use_column_width=True)
            else:
                st.image(img, caption=f"Page {i+1}", use_column_width=True)

    # --- QA / Validation Info ---
    if "qa" in result:
        st.subheader("✅ Validation / QA Info")
        st.json(result["qa"])

# --- Footer ---
st.markdown("---")
st.markdown(
    "Built with ❤️ using Streamlit and your custom Document Extraction Agent pipeline."
)
