import os
import json
from google import genai
from google.genai import types
from dotenv import load_dotenv
from database import init_database, save_sighting, get_sighting_stats
from PIL import Image
import io

load_dotenv()

client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))


def identify_species(image_path: str) -> dict:
    """Send image to Gemini and get species identification."""

    print(f"\n🔍 Analyzing image: {image_path}")
    print("⏳ Please wait...\n")

    image = Image.open(image_path)
    buffer = io.BytesIO()
    fmt = "JPEG" if image_path.lower().endswith((".jpg", ".jpeg")) else "PNG"
    image.save(buffer, format=fmt)
    buffer.seek(0)
    media_type = "image/jpeg" if fmt == "JPEG" else "image/png"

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


def main():
    """Main function to run the identifier."""

    init_database()

    print("╔══════════════════════════════════════╗")
    print("   🦅 Wildlife Species Identifier 🦋   ")
    print("╚══════════════════════════════════════╝")

    while True:
        print("\nWhat would you like to do?")
        print("  1 - Identify a species from an image")
        print("  2 - View my sighting history")
        print("  3 - Quit")

        choice = input("\nEnter choice (1/2/3): ").strip()

        if choice == "1":
            image_path = input("Enter the path to your image: ").strip()

            try:
                result = identify_species(image_path)

                print(f"""
    ╔══════════════════════════════════════╗

    🦅 Species    : {result.get('species')}
    📋 Category   : {result.get('category')}
    🌍 Habitat    : {result.get('habitat')}
    📊 Confidence : {result.get('confidence')}

    📖 Fun Fact:
    {result.get('fun_fact')}

    ╚══════════════════════════════════════╝
                """)

                save = input("Save this sighting? (y/n): ").strip().lower()
                if save == "y":
                    save_sighting(result, image_path)

            except FileNotFoundError as e:
                print(f"❌ Error: {e}")
            except ValueError as e:
                print(f"❌ Error: {e}")
            except json.JSONDecodeError:
                print("❌ Could not parse response. Try again.")
            except Exception as e:
                print(f"❌ Unexpected error: {e}")

        elif choice == "2":
            get_sighting_stats()

        elif choice == "3":
            print("\n👋 Happy exploring!")
            break

        else:
            print("❌ Invalid choice. Enter 1, 2 or 3.")


if __name__ == "__main__":
    main()