from flask import Flask, request, jsonify, send_from_directory
import pandas as pd
import joblib
import os
from flask_cors import CORS
from dotenv import load_dotenv
import google.generativeai as genai
import datetime
import numpy as np

# Load environment variables
load_dotenv()

app = Flask(__name__, static_folder="../frontend", static_url_path="/")
CORS(app)

# Configure Gemini API
genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))

MODEL = "models/gemini-2.5-flash"

# ✅ Load trained model
model_path = os.path.join(os.path.dirname(__file__), "productivity_model.pkl")
if os.path.exists(model_path):
    model = joblib.load(model_path)
else:
    model = None

@app.route("/")
def serve_frontend():
    return send_from_directory(app.static_folder, "index.html")

@app.route("/<path:path>")
def serve_static(path):
    return send_from_directory(app.static_folder, path)

# ✅ Summarization API
@app.route("/summarize", methods=["POST"])
def summarize():
    try:
        data = request.get_json()
        text_input = data.get("text", "")
        if not text_input:
            return jsonify({"error": "No input text provided"}), 400

        gemini_model = genai.GenerativeModel(MODEL)
        response = gemini_model.generate_content(f"Summarize this weekly progress: {text_input}")
        summary = response.text.strip()

        # Load chart data
        csv_path = os.path.join(os.path.dirname(__file__), "data.csv")
        if os.path.exists(csv_path):
            df = pd.read_csv(csv_path).tail(7)
            mapping = {"Low": 1, "Average": 2, "Productive": 3}
            df["Score"] = df["Productivity_Level"].map(mapping)
            df["Score"] = df["Score"].fillna(0)  # ✅ Replace NaN with 0
            days = df["Date"].astype(str).tolist()
            scores = df["Score"].astype(float).tolist()
        else:
            days, scores = [], []

        # ✅ Ensure all scores are valid numbers
        clean_scores = [float(s) if isinstance(s, (int, float, np.number)) else 0 for s in scores]

        return jsonify({
            "summary": summary,
            "days": days,
            "scores": clean_scores
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500



# ✅ Productivity data API (used by chart)
@app.route("/api/productivity_data")
def productivity_data():
    try:
        csv_path = os.path.join(os.path.dirname(__file__), "data.csv")
        df = pd.read_csv(csv_path)

        # Ensure correct column names and drop missing values
        df = df.tail(7).fillna("")

        # Normalize text (make sure mapping works)
        df["Productivity_Level"] = df["Productivity_Level"].str.strip().str.title()

        # Map productivity levels to numeric scores safely
        mapping = {"Low": 1, "Average": 2, "Productive": 3}
        df["Score"] = df["Productivity_Level"].map(mapping)

        # Handle unmapped or NaN scores (replace with 0)
        df["Score"] = df["Score"].fillna(0).astype(int)

        # Prepare chart data
        days = df["Date"].astype(str).tolist()
        scores = df["Score"].tolist()

        # ✅ Add fallback if all scores are zero (to avoid blank chart)
        if all(score == 0 for score in scores):
            # Example fallback random data
            import numpy as np
            today = datetime.date.today()
            days = [(today - datetime.timedelta(days=i)).isoformat() for i in range(6, -1, -1)]
            scores = list(np.random.randint(1, 4, size=7))
            summary = "No valid score data found — showing simulated progress."
        else:
            # Generate summary via Gemini
            summary_prompt = f"""
            Analyze the following productivity data and summarize trends:
            {df.to_dict(orient='records')}
            """
            gemini_model = genai.GenerativeModel(MODEL)
            response = gemini_model.generate_content(summary_prompt)
            summary = response.text.strip()

        return jsonify({
            "days": days,
            "scores": scores,
            "summary": summary
        })

    except Exception as e:
        return jsonify({"error": str(e)})

if __name__ == "__main__":
    app.run(port=5000, debug=True)
