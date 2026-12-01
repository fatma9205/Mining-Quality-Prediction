import math
from pathlib import Path

import joblib
import pandas as pd
import streamlit as st

st.set_page_config(page_title="Mining Quality Prediction", page_icon="⛏️", layout="wide")
BASE_DIR = Path(__file__).resolve().parent

@st.cache_resource
def load_files():
    model = joblib.load(BASE_DIR / "best_model.pkl")
    features = joblib.load(BASE_DIR / "feature_names.pkl")
    defaults = joblib.load(BASE_DIR / "default_values.pkl")
    return model, list(features), defaults

st.title("⛏️ Smart Mining Quality Prediction System")
st.write("Estimate silica concentration using mining process measurements.")
st.info("Machine Learning Model: Linear Regression")
st.warning("Academic prototype: Limited predictive performance. Do not use as a replacement for laboratory testing.")

try:
    model, feature_names, default_values = load_files()
except Exception as error:
    st.error(f"Unable to load deployment files: {error}")
    st.stop()

if hasattr(model, "feature_names_in_") and list(model.feature_names_in_) != feature_names:
    st.error("Saved feature names do not match the trained model.")
    st.stop()

st.header("Enter Mining Process Measurements")
input_data = {}
columns = st.columns(3)
ratio = "feed_silica_iron_ratio"
for i, feature in enumerate(feature_names):
    if feature == ratio:
        continue
    default = float(default_values.get(feature, 0.0))
    if not math.isfinite(default):
        default = 0.0
    input_data[feature] = columns[i % 3].number_input(
        label=feature, value=default, format="%.4f", key=f"feature_{i}"
    )

if st.button("Predict Silica Concentration", type="primary"):
    if ratio in feature_names:
        if "% Iron Feed" not in input_data or "% Silica Feed" not in input_data:
            st.error("The feed measurements needed to calculate the ratio are missing.")
            st.stop()
        if input_data["% Iron Feed"] == 0:
            st.error("Iron Feed must not be zero.")
            st.stop()
        input_data[ratio] = input_data["% Silica Feed"] / input_data["% Iron Feed"]

    input_df = pd.DataFrame([input_data], columns=feature_names)
    try:
        prediction = float(model.predict(input_df)[0])
    except Exception as error:
        st.error(f"Prediction failed: {error}")
        st.stop()

    st.header("Prediction Results")
    if not math.isfinite(prediction) or prediction < 0 or prediction > 100:
        st.error("Prediction is outside the valid percentage range.")
    else:
        st.metric("Predicted Silica Concentration", f"{prediction:.4f}%")
        if prediction <= 2:
            st.success("Estimated Quality Category: Low Impurity")
        elif prediction <= 3.5:
            st.warning("Estimated Quality Category: Moderate Impurity")
        else:
            st.error("Estimated Quality Category: High Impurity")
    st.caption("Quality categories use project-defined thresholds, not validated industrial standards.")

st.header("Business Value")
st.write("This prototype demonstrates how machine learning could support quality estimation and production monitoring in mining plants.")
st.divider()
st.caption("CDS 4003 | Data Science for Business Application | Final Project")
