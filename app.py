import os
import json
from google import genai
from google.genai import types
from flask import Flask, render_template, request, jsonify
from dotenv import load_dotenv
from database import init_database, save_sighting, get_all_sightings
import base64
import io
from PIL import Image

load_dotenv()

app = Flask(__name__)
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

# Initialize database on startup
init_database()


def identify_from_base64(image_data: str, media_type: str) -> dict:
    """Send base64 image to Gemini for identification."""

    image_bytes = base64.b64decode(image_data)
    image = Image.open(io.BytesIO(image_bytes))

    # Convert PIL image back to bytes for Gemini
    buffer = io.BytesIO()
    fmt = "JPEG" if media_type == "image/jpeg" else "PNG"
    image.save(buffer, format=fmt)
    buffer.seek(0)

    prompt = """You are an expert wildlife identifier specializing in birds and insects.
    Analyze this image and identify the species.

    Respond ONLY with a JSON object in this exact format, no extra text, no markdown:
    {
        "species": "full species name",
        "category": "Bird or Insect",
        "habitat": "where this species typically lives",
        "confidence": "High, Medium or Low",
        "fun_fact": "one interesting fact about this species"
    }

    If the image does not contain a bird or insect, respond with:
    {
        "species": "Not a bird or insect",
        "category": "Unknown",
        "habitat": "N/A",
        "confidence": "High",
        "fun_fact": "Please upload an image of a bird or insect!"
    }
    """

    response = client.models.generate_content(
        model="gemini-2.0-flash-lite",
        contents=[
            types.Part.from_bytes(data=buffer.read(), mime_type=media_type),
            prompt
        ]
    )

    response_text = response.text.strip()

    # Strip markdown code fences if present
    if response_text.startswith("```"):
        response_text = response_text.split("```")[1]
        if response_text.startswith("json"):
            response_text = response_text[4:]

    result = json.loads(response_text.strip())
    return result


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/history")
def history():
    df = get_all_sightings()
    sightings = df.to_dict(orient="records") if not df.empty else []
    return render_template("history.html", sightings=sightings)


@app.route("/identify", methods=["POST"])
def identify():
    try:
        data = request.get_json()
        image_data = data.get("image_data")
        media_type = data.get("media_type", "image/jpeg")

        if not image_data:
            return jsonify({"error": "No image provided"}), 400

        # Strip base64 header if present
        if "," in image_data:
            image_data = image_data.split(",")[1]

        result = identify_from_base64(image_data, media_type)
        return jsonify(result)

    except json.JSONDecodeError:
        return jsonify({"error": "Could not parse response, try again"}), 500
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/save", methods=["POST"])
def save():
    try:
        data = request.get_json()
        result = data.get("result")
        image_path = data.get("image_path", "web_upload")

        if not result:
            return jsonify({"error": "No result to save"}), 400

        save_sighting(result, image_path)
        return jsonify({"message": "Sighting saved successfully!"})

    except Exception as e:
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    app.run(debug=True)