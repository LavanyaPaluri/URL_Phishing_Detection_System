from flask import Flask, render_template, request
import pandas as pd
import joblib
import re
from urllib.parse import urlparse

app = Flask(__name__)

# Load model and feature columns
model = joblib.load("model.pkl")
feature_columns = joblib.load("feature_columns.pkl")

# Feature extraction (MUST match training)
def extract_features_from_url(url):
    parsed = urlparse(url)
    hostname = parsed.hostname or ""

    features = {
        "length_url": len(url),
        "length_hostname": len(hostname),
        "ip": 1 if re.match(r"(\d+\.){3}\d+", hostname) else 0,
        "nb_dots": url.count("."),
        "nb_hyphens": url.count("-"),
        "nb_at": url.count("@"),
        "nb_qm": url.count("?"),
        "nb_and": url.count("&"),
        "nb_or": url.count("|"),
        "nb_eq": url.count("="),
        "nb_underscore": url.count("_"),
        "nb_tilde": url.count("~"),
        "nb_percent": url.count("%"),
        "nb_slash": url.count("/"),
        "nb_star": url.count("*"),
        "nb_colon": url.count(":"),
        "nb_comma": url.count(","),
        "nb_semicolumn": url.count(";"),
        "nb_dollar": url.count("$"),
        "nb_space": url.count(" "),
        "nb_www": url.lower().count("www"),
        "https_token": 1 if url.startswith("https") else 0,
    }

    df = pd.DataFrame([features])

    # Align with training features
    for col in feature_columns:
        if col not in df.columns:
            df[col] = 0

    return df[feature_columns]


@app.route("/", methods=["GET"])
def home():
    return render_template("index.html")


@app.route("/predict", methods=["POST"])
def predict():
    input_url = request.form["url"]

    features = extract_features_from_url(input_url)
    prediction = model.predict(features)[0]

    result = "Phishing Website 🚨" if prediction == 1 else "Legitimate Website ✅"

    return render_template(
        "index.html",
        input_url=input_url,
        prediction_text=result
    )


if __name__ == "__main__":
    app.run(debug=True)
