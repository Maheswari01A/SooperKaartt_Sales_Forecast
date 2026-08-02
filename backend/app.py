
# ============================================================
# SuperKart Sales Forecasting API
# ------------------------------------------------------------
# This Flask application exposes REST APIs for:
#
# 1. Single Sales Forecast
# 2. Batch Sales Forecast
#
# The application loads the serialized Machine Learning pipeline
# and serves forecast requests from the Streamlit frontend.
# ============================================================

# ============================================================
# Import Required Libraries
# ============================================================

import pandas as pd
import joblib

from flask import Flask
from flask import request
from flask import jsonify

import logging
import sys

# ============================================================
# Initialize Flask Application
# ============================================================

superkart_api = Flask("superkart_sales_api")

# ============================================================
# Configure Logging
# ============================================================

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    handlers=[
        logging.StreamHandler(sys.stdout)
    ]
)

logger = logging.getLogger(__name__)

logger.info("SuperKart Sales Forecasting API started.")

# ============================================================
# Load Serialized Machine Learning Pipeline
# ============================================================

# The serialized pipeline already contains:
#
# • Data preprocessing
# • One-Hot Encoding
# • Feature Scaling (if applicable)
# • Random Forest Regressor
#
# Therefore, no preprocessing is required inside the API.

model = joblib.load(
    "superkart_sales_prediction_model_v1_0.joblib"
)

logger.info("Random Forest pipeline loaded successfully.")

# ============================================================
# Health Check Endpoint
# ============================================================

@superkart_api.route("/", methods=["GET"])
def home():

    """
    Health Check Endpoint

    Purpose
    -------
    Verifies that the SuperKart Sales Forecasting
    API is running successfully.
    """

    logger.info("Health check endpoint invoked.")

    html = """
    <!DOCTYPE html>

    <html>

    <head>

        <title>SuperKart Sales Forecasting API</title>

        <style>

            body{

                font-family:Arial;

                background:#F5F5F5;

                text-align:center;

                margin-top:80px;

            }

            h1{

                color:#4F46E5;

            }

            p{

                font-size:18px;

            }

        </style>

    </head>

    <body>

        <h1>

        🛒 SuperKart Sales Forecasting API

        </h1>

        <p>

        API Status :
        <b>Running Successfully</b>

        </p>

        <hr>

        <p>

        Available Endpoints

        </p>

        <p>

        POST /v1/forecast

        </p>

        <p>

        POST /v1/forecastbatch

        </p>

    </body>

    </html>

    """

    return html


# ============================================================
# Single Sales Forecast Endpoint
# ============================================================

@superkart_api.route("/v1/forecast", methods=["POST"])
def forecast_sales():

    """
    Endpoint

        POST /v1/forecast

    Description

        Forecast Product Store Sales Total
        for a single product-store combination.

    Request

        JSON

    Response

        JSON

    """

    try:

        # ----------------------------------------------------
        # Read JSON payload received from frontend
        # ----------------------------------------------------

        data = request.get_json()

        logger.info("Forecast request received.")

        # ----------------------------------------------------
        # Validate mandatory fields
        # ----------------------------------------------------

        required_fields = [

            "Product_Weight",

            "Product_Sugar_Content",

            "Product_Allocated_Area",

            "Product_Type",

            "Product_MRP",

            "Store_Id",

            "Store_Size",

            "Store_Location_City_Type",

            "Store_Type",

            "Store_Age"

        ]

        missing_fields = [

            field

            for field in required_fields

            if field not in data

        ]

        if len(missing_fields) > 0:

            return jsonify(

                {

                    "error":

                    f"Missing required fields : {missing_fields}"

                }

            ),400

        # ----------------------------------------------------
        # Convert JSON payload into DataFrame
        # ----------------------------------------------------

        input_df = pd.DataFrame([{

            "Product_Weight":

                float(data["Product_Weight"]),

            "Product_Sugar_Content":

                data["Product_Sugar_Content"],

            "Product_Allocated_Area":

                float(data["Product_Allocated_Area"]),

            "Product_Type":

                data["Product_Type"],

            "Product_MRP":

                float(data["Product_MRP"]),

            "Store_Id":

                data["Store_Id"],

            "Store_Size":

                data["Store_Size"],

            "Store_Location_City_Type":

                data["Store_Location_City_Type"],

            "Store_Type":

                data["Store_Type"],

            "Store_Age":

                int(data["Store_Age"])

        }])

        logger.info("Input dataframe created successfully.")

        # ----------------------------------------------------
        # Forecast Sales
        # ----------------------------------------------------

        forecast = model.predict(input_df)[0]

        forecast = round(float(forecast),2)

        logger.info(f"Forecast generated : {forecast}")

        # ----------------------------------------------------
        # Return Forecast
        # ----------------------------------------------------

        return jsonify(

            {

                "Forecasted_Product_Store_Sales_Total":

                forecast

            }

        )

    except Exception as e:

        logger.exception("Forecast failed.")

        return jsonify(

            {

                "error":

                str(e)

            }

        ),500



# ============================================================
# Batch Sales Forecast Endpoint
# ============================================================

@superkart_api.route("/v1/forecastbatch", methods=["POST"])
def forecast_sales_batch():

    """
    Endpoint

        POST /v1/forecastbatch

    Description

        Forecast Product Store Sales Total for multiple
        product-store combinations provided in a CSV file.

    Request

        Multipart Form Data

            file : CSV file

    Response

        JSON

            Original dataset along with the
            Forecasted_Product_Store_Sales_Total column.

    """

    try:

        logger.info("Batch forecast request received.")

        # ----------------------------------------------------
        # Check whether a file is uploaded
        # ----------------------------------------------------

        if "file" not in request.files:

            return jsonify(

                {

                    "error":

                    "No CSV file uploaded."

                }

            ),400

        file = request.files["file"]

        # ----------------------------------------------------
        # Read uploaded CSV file
        # ----------------------------------------------------

        batch_df = pd.read_csv(file)

        logger.info(

            f"Uploaded dataset contains {len(batch_df)} records."

        )

        # ----------------------------------------------------
        # Validate mandatory columns
        # ----------------------------------------------------

        required_columns = [

            "Product_Weight",

            "Product_Sugar_Content",

            "Product_Allocated_Area",

            "Product_Type",

            "Product_MRP",

            "Store_Id",

            "Store_Size",

            "Store_Location_City_Type",

            "Store_Type",

            "Store_Age"

        ]

        missing_columns = [

            column

            for column in required_columns

            if column not in batch_df.columns

        ]

        if len(missing_columns) > 0:

            return jsonify(

                {

                    "error":

                    f"Missing columns : {missing_columns}"

                }

            ),400

        # ----------------------------------------------------
        # Generate forecasts
        # ----------------------------------------------------

        forecasts = model.predict(batch_df)

        # ----------------------------------------------------
        # Append forecasts to uploaded dataset
        # ----------------------------------------------------

        batch_df[
            "Forecasted_Product_Store_Sales_Total"
        ] = forecasts.round(2)

        logger.info("Batch forecasting completed successfully.")

        # ----------------------------------------------------
        # Return complete dataset
        # ----------------------------------------------------

        return jsonify(

            batch_df.to_dict(
                orient="records"
            )

        )

    except Exception as e:

        logger.exception("Batch forecasting failed.")

        return jsonify(

            {

                "error":

                str(e)

            }

        ),500


# ============================================================
# Run Flask Application
# ============================================================

if __name__ == "__main__":

    logger.info(

        "Starting SuperKart Sales Forecasting API..."

    )

    superkart_api.run(

        host="0.0.0.0",

        port=7860,

        debug=False

    )
