# backend/summarizer.py
import google.generativeai as genai
import os
import pandas as pd
import json
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Configure Gemini
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))
model = genai.GenerativeModel("models/gemini-2.0-flash")

def generate_summary(data=None, csv_path=None):
    """
    Generate a 7-day productivity summary.
    Accepts either:
      - data: list of dicts [{'day': 'Monday', 'predicted_productivity': 'Productive'}, ...]
      - csv_path: path to a CSV file with daily logs
    """

    try:
        if data is not None:
            # Convert list/dict to text
            text_summary = json.dumps(data, indent=2)
        else:
            # Fallback: read from CSV
            if csv_path is None:
                csv_path = os.path.join(os.path.dirname(__file__), "data.csv")
            df = pd.read_csv(csv_path)
            df = df.tail(7)
            text_summary = df.to_json(orient="records", indent=2)

        # Build AI prompt
        prompt = f"""
        You are an AI productivity analyst.
        Analyze this 7-day productivity data and summarize performance trends:

        {text_summary}

        Write a short (2–3 sentence) motivational summary highlighting
        improvements, patterns, or consistency levels.
        """

        # Generate summary
        response = model.generate_content(prompt)
        if not response or not getattr(response, "text", None):
            return "No summary generated. Please check your data or API connection."

        return response.text.strip()

    except Exception as e:
        return f"Error generating summary: {e}"

if __name__ == "__main__":
    # Example usage (mock data)
    sample_data = [
        {"day": "Monday", "predicted_productivity": "Average"},
        {"day": "Tuesday", "predicted_productivity": "Low"},
        {"day": "Wednesday", "predicted_productivity": "Productive"},
        {"day": "Thursday", "predicted_productivity": "Productive"},
        {"day": "Friday", "predicted_productivity": "Average"},
        {"day": "Saturday", "predicted_productivity": "Low"},
        {"day": "Sunday", "predicted_productivity": "Productive"}
    ]
    print(generate_summary(sample_data))
