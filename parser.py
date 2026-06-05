import os
# pyrefly: ignore [missing-import]
from dotenv import load_dotenv
# pyrefly: ignore [missing-import]
from google import genai
# pyrefly: ignore [missing-import]
from google.genai import types
# pyrefly: ignore [missing-import]
from pydantic import ValidationError
# Import our absolute source of truth
from model import SpacerPart

# Load the hidden API key from the .env file
load_dotenv()

# Initialize the Gemini Client
# It automatically looks for GEMINI_API_KEY in your environment variables
client = genai.Client()

def extract_cad_parameters(user_prompt: str):
    print("Sending prompt to Gemini for extraction...")
    
    try:
        # We call the model and strictly enforce our Pydantic schema
        response = client.models.generate_content(
            model='gemini-2.5-flash',
            contents=user_prompt,
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                response_schema=SpacerPart,
                temperature=0.1, # Keep it low so the AI doesn't get "creative" with math
            ),
        )
        
        # Pydantic validates the AI's raw text response
        validated_data = SpacerPart.model_validate_json(response.text)
        print("\n[SUCCESS] Perfect JSON extracted:")
        print(validated_data.model_dump_json(indent=2))
        
        return validated_data

    except ValidationError as e:
        # If the AI misses a required field, Pydantic catches it here!
        print("\n[ERROR] VALIDATION ERROR: Missing or incorrect data!")
        print(e)
        return None

# --- Testing the Engine ---
if __name__ == "__main__":
    # A messy prompt a factory worker might type
    test_prompt = """
    I need a spacer made out of 316L stainless. 
    Put two 16mm holes in it, spaced out. One at X:25, Y:-34 and the other at X:325, Y:-34.
    Make sure they are through holes with an H7 tolerance.
    """
    
    extract_cad_parameters(test_prompt)