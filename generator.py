# pyrefly: ignore [missing-import]
import cadquery as cq
# pyrefly: ignore [missing-import]
from model import SpacerPart

def generate_step_file(part_data: SpacerPart, output_filename="spacer_output.step"):
    """
    Takes validated Pydantic data and mathematically generates a 3D STEP file.
    """
    print("\n[CAD ENGINE] Initializing geometry kernel...")
    
    # 1. Extract the block dimensions from our JSON
    length = part_data.dimensions.length
    width = part_data.dimensions.width
    thickness = part_data.dimensions.thickness
    
    print(f"[CAD ENGINE] Building base block: {length}mm x {width}mm x {thickness}mm")
    
    # Create the solid metal block using CadQuery's Workplane
    # It centers the block at coordinates (0,0) by default
    part = cq.Workplane("XY").box(length, width, thickness)
    
    # 2. Iterate through our geometry features and execute them
    for feature in part_data.geometry_features:
        if feature.type == "hole" and feature.coordinates:
            print(f"[CAD ENGINE] Drilling {feature.count} hole(s) of diameter {feature.diameter}mm...")
            
            # CadQuery needs a list of (X, Y) tuples to know where to drill
            drill_points = [(coord.x, coord.y) for coord in feature.coordinates]
            
            # We push the coordinates onto the top face, then execute a boolean cut (hole)
            part = part.faces(">Z").workplane().pushPoints(drill_points).hole(feature.diameter)
            
    # 3. Export the final mathematical shape
    print(f"[CAD ENGINE] Exporting 3D geometry to {output_filename}...")
    cq.exporters.export(part, output_filename)
    
    print("[SUCCESS] 3D STEP file successfully generated!")
    return output_filename

# --- Testing the CAD Engine ---
if __name__ == "__main__":
    # We will simulate the perfect JSON output our AI would give us
    # after the clarification loop finishes.
    mock_json = """
    {
      "part_metadata": {
        "part_name": "spacer",
        "material": "316L Stainless",
        "surface_treatment": "None"
      },
      "dimensions": {
        "length": 100.0,
        "width": 50.0,
        "thickness": 15.0
      },
      "geometry_features": [
        {
          "type": "hole",
          "diameter": 16.0,
          "tolerance": "H7",
          "depth": "through",
          "count": 2,
          "coordinates": [
            {"x": 25.0, "y": 0.0},
            {"x": -25.0, "y": 0.0}
          ]
        }
      ]
    }
    """
    
    # Load the mock JSON into our strict Pydantic model
    validated_part = SpacerPart.model_validate_json(mock_json)
    
    # Run the generator!
    generate_step_file(validated_part)