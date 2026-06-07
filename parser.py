import os
# pyrefly: ignore [missing-import]
from dotenv import load_dotenv
# pyrefly: ignore [missing-import]
from google import genai
# pyrefly: ignore [missing-import]
from google.genai import types, errors
# pyrefly: ignore [missing-import]
from pydantic import ValidationError
# Import our absolute source of truth
from model import SpacerPart

# Load the hidden API key from the .env file
load_dotenv()

# Initialize the Gemini Client
client = genai.Client()



# ==========================================
# AGENT 1: THE EXTRACTOR
# Role: Strict data parsing and JSON mapping. 
# Behavior: Deterministic (Temperature 0.1). Forces Pydantic schema compliance.
# ==========================================
def extract_cad_parameters(user_prompt: str):
    print("Sending prompt to Gemini for extraction...")
    
    try:
        # We call the model and strictly enforce our Pydantic schema
        response = client.models.generate_content(
            model='gemini-2.5-flash',
            contents=user_prompt,
            config=types.GenerateContentConfig(
                system_instruction="You are a strict data extraction engine for a machine shop. If a parameter (like coordinates, material, or dimensions) is not explicitly stated or cannot be logically deduced from the prompt, you MUST set it to null. Do not guess or invent values.",
                response_mime_type="application/json",
                response_schema=SpacerPart,
                temperature=0.1,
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
        
    except errors.APIError as e:
        print(f"\n[ERROR] Gemini API Error: {e.message}")
        print("The Google servers are currently experiencing high demand. Please try running the script again in a few seconds.")
        return None



# ==========================================
# AGENT 2: THE COMMUNICATOR (CLARIFICATION LOOP)
# Role: Human-in-the-loop exception handling.
# Behavior: Conversational. Reads validation errors and asks the worker for missing dimensions.
# ==========================================
def check_and_clarify(validated_data, original_prompt: str):
    missing_items = []
    
    # 1. Check for missing block dimensions
    if validated_data.dimensions.length is None:
        missing_items.append("Overall Length of the part")
    if validated_data.dimensions.width is None:
        missing_items.append("Overall Width of the part")
    if validated_data.dimensions.thickness is None:
        missing_items.append("Thickness of the material")

    # 2. Check for missing hole coordinates
    for feature in validated_data.geometry_features:
        if feature.coordinates is None:
            missing_items.append(f"X/Y coordinates for the {feature.diameter}mm {feature.type}")
    
    # If nothing is missing, we give the green light!
    if not missing_items:
        print("\n[READY] All critical data is present! Ready to generate CAD file.")
        return True
        
    # If data IS missing, trigger the Agentic Loop
    print(f"\n[WARNING] Missing critical data detected: {missing_items}")
    print("Triggering Agentic Clarification Loop...\n")
    
    system_prompt = f"""
    A factory floor worker submitted this request: "{original_prompt}"
    However, they forgot to provide the following critical dimensions: {missing_items}.
    You are a professional machinist assistant. Write a short, polite question asking the worker to provide exactly this missing information so you can safely program the CNC machine. Do not use robotic jargon.
    """
    
    response = client.models.generate_content(
        model='gemini-2.5-flash',
        contents=system_prompt,
    )
    
    print("[BOT] PrecisionX asks the worker:")
    print(f"> {response.text}")
    return False

    

# --- Testing the Engine ---
if __name__ == "__main__":
    # The lazy worker prompt
    test_prompt = "Need a steel spacer with a 16mm hole."
    
    # Step A: Try to extract the JSON
    extracted_json = extract_cad_parameters(test_prompt)
    
    # Step B: If extraction worked, check for missing data
    if extracted_json:
        check_and_clarify(extracted_json, test_prompt)