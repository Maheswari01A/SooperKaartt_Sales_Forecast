
# ============================================================
# Import Required Libraries
# ============================================================

import streamlit as st
import pandas as pd
import requests

# ============================================================
# Backend API Configuration
# ============================================================

# Docker service name for the Flask backend.
# When deploying on Hugging Face Spaces, replace this URL
# with your deployed backend URL.

BACKEND_URL = "http://backend:7860"

# Example after deployment:
# BACKEND_URL = "https://<your-backend-space>.hf.space"

# ============================================================
# Configure Streamlit Web Application
# ============================================================

st.set_page_config(
    page_title="SuperKart Sales Forecasting Platform",
    page_icon="🛒",
    layout="wide"
)

# ============================================================
# Application Header
# ============================================================

st.title("🛒 SuperKart Sales Forecasting Platform")

st.markdown("""
Welcome to the **SuperKart Sales Forecasting Platform**.

This application helps SuperKart estimate the expected
**Product Store Sales Total** using Machine Learning.

The forecasting solution assists business teams in:

- 📈 Forecasting future sales revenue
- 📦 Optimizing inventory planning
- 🚚 Improving procurement decisions
- 🏬 Supporting regional sales strategy
- 📊 Enabling data-driven business decisions

The forecasting model deployed behind this application is a
**Random Forest Regressor** trained using historical SuperKart
sales data.
""")

st.divider()

# ============================================================
# Online Sales Forecast
# ============================================================

st.header("📈 Online Sales Forecast")

st.write(
    """
    Enter the product and store details below to forecast the
    expected **Product Store Sales Total** for a single
    product-store combination.
    """
)


# ============================================================
# Collect Product and Store Information
# ============================================================

# Create two columns for better user experience

col1, col2 = st.columns(2)

# ============================================================
# Product Information
# ============================================================

with col1:

    Product_Weight = st.number_input(
        label="Product Weight",  min_value=0.0, value=12.50,  step=0.10,         
        help="Weight of the product."
    )

    Product_Sugar_Content = st.selectbox(
        label="Product Sugar Content",  
        options=[ "Low Sugar", "Regular",  "No Sugar" ]    )

    Product_Allocated_Area = st.number_input(
        label="Product Allocated Area", min_value=0.0, value=0.07,step=0.01, 
        help="Allocated display area of the product inside the store." )

    Product_Type = st.selectbox(
        label="Product Type",
        options=[
            "Frozen Foods",
            "Dairy",
            "Canned",
            "Baking Goods",
            "Health and Hygiene",
            "Snack Foods",
            "Meat",
            "Household",
            "Hard Drinks",
            "Fruits and Vegetables",
            "Breads",
            "Soft Drinks",
            "Breakfast",
            "Others",
            "Starchy Foods",
            "Seafood"
        ]
    )

    Product_MRP = st.number_input(
        label="Product MRP",
        min_value=0.0,
        value=150.00,
        step=1.00,
        help="Maximum Retail Price of the product."
    )

# ============================================================
# Store Information
# ============================================================

with col2:

    Store_Id = st.selectbox(
        label="Store ID",
        options=[
            "OUT001",
            "OUT002",
            "OUT003",
            "OUT004"
        ]
    )

    Store_Size = st.selectbox(
        label="Store Size",
        options=[
            "Small",
            "Medium",
            "High"
        ]
    )

    Store_Location_City_Type = st.selectbox(
        label="Store Location City Type",
        options=[
            "Tier 1",
            "Tier 2",
            "Tier 3"
        ]
    )

    Store_Type = st.selectbox(
        label="Store Type",
        options=[
            "Departmental Store",
            "Food Mart",
            "Supermarket Type1",
            "Supermarket Type2"
        ]
    )

    Store_Age = st.number_input(
        label="Store Age (Years)",
        min_value=1,
        value=15,
        step=1,
        help="Age of the retail store."
    )

st.divider()

# ============================================================
# Generate Sales Forecast
# ============================================================

if st.button(
    "📈 Generate Sales Forecast",
    type="primary",
    use_container_width=True
):

    # --------------------------------------------------------
    # Create JSON payload for the Flask backend
    # --------------------------------------------------------

    input_data = {

        "Product_Weight": Product_Weight,

        "Product_Sugar_Content": Product_Sugar_Content,

        "Product_Allocated_Area": Product_Allocated_Area,

        "Product_Type": Product_Type,

        "Product_MRP": Product_MRP,

        "Store_Id": Store_Id,

        "Store_Size": Store_Size,

        "Store_Location_City_Type": Store_Location_City_Type,

        "Store_Type": Store_Type,

        "Store_Age": Store_Age

    }

    # --------------------------------------------------------
    # Send request to the Flask Forecast API
    # --------------------------------------------------------

    try:

        with st.spinner("Generating sales forecast..."):

            response = requests.post(

                f"{BACKEND_URL}/v1/forecast",

                json=input_data

            )

        if response.status_code == 200:

            result = response.json()

            forecast = result[
                "Forecasted_Product_Store_Sales_Total"
            ]

            st.success(
                "Sales forecast generated successfully."
            )

            st.metric(
                label="Forecasted Product Store Sales Total",
                value=f"₹ {forecast:,.2f}"
            )

        else:

            st.error(
                f"API Error ({response.status_code})"
            )

            st.write(response.json())

    except Exception as e:

        st.error(
            f"Unable to connect to the backend service.\n\n{e}"
        )

st.divider()


# ============================================================
# Batch Sales Forecast
# ============================================================

st.header("📊 Batch Sales Forecast")

st.write(
    """
    Upload a CSV file containing multiple product-store records to
    forecast **Product Store Sales Total** for all records in a
    single request.
    """
)

# ------------------------------------------------------------
# Upload CSV file
# ------------------------------------------------------------

uploaded_file = st.file_uploader(

    label="Upload Batch CSV File",

    type=["csv"],

    help="Upload a CSV file containing product and store information."

)

# ------------------------------------------------------------
# Generate Batch Forecast
# ------------------------------------------------------------

if uploaded_file is not None:

    st.success("CSV file uploaded successfully.")

    # Display uploaded dataset

    input_batch = pd.read_csv(uploaded_file)

    st.subheader("Uploaded Dataset")

    st.dataframe(
        input_batch,
        use_container_width=True
    )

    if st.button(
        "📈 Generate Batch Sales Forecast",
        type="primary",
        use_container_width=True
    ):

        try:

            # Reset file pointer before sending to backend
            uploaded_file.seek(0)

            with st.spinner(
                "Generating batch sales forecasts..."
            ):

                response = requests.post(

                    f"{BACKEND_URL}/v1/forecastbatch",

                    files={
                        "file": (
                            uploaded_file.name,
                            uploaded_file,
                            "text/csv"
                        )
                    }

                )

            if response.status_code == 200:

                forecast_df = pd.DataFrame(
                    response.json()
                )

                st.success(
                    "Batch sales forecasting completed successfully."
                )

                st.metric(
                    label="Records Processed",
                    value=len(forecast_df)
                )

                st.subheader(
                    "Forecast Results"
                )

                st.dataframe(
                    forecast_df,
                    use_container_width=True
                )

                # --------------------------------------------
                # Download Forecast Results
                # --------------------------------------------

                csv = forecast_df.to_csv(
                    index=False
                ).encode("utf-8")

                st.download_button(

                    label="⬇️ Download Forecast Results",

                    data=csv,

                    file_name="SuperKart_Sales_Forecast.csv",

                    mime="text/csv"

                )

            else:

                st.error(

                    f"API Error ({response.status_code})"

                )

                st.write(response.json())

        except Exception as e:

            st.error(

                f"Unable to connect to the backend service.\n\n{e}"

            )

