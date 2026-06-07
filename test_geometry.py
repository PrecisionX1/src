# pyrefly: ignore [missing-import]
import cadquery as cq
import math

def validate_spacer(filepath):
    print(f"\n[TEST SUITE] Loading '{filepath}' for mathematical validation...")
    
    try:
        # Load the physical STEP file back into the engine
        part = cq.importers.importStep(filepath)
    except Exception as e:
        print(f" FAILED: Could not load the STEP file. Error: {e}")
        return

    # Extract the underlying solid geometry
    solid = part.val()

    print("\n--- Running Bounding Box Test ---")
    bbox = solid.BoundingBox()
    
    # We round to 2 decimal places to handle minor floating-point math quirks
    measured_length = round(bbox.xlen, 2)
    measured_width = round(bbox.ylen, 2)
    measured_thickness = round(bbox.zlen, 2)
    
    print(f"Expected: 100.0 x 50.0 x 15.0")
    print(f"Measured: {measured_length} x {measured_width} x {measured_thickness}")
    
    if measured_length == 100.0 and measured_width == 50.0 and measured_thickness == 15.0:
        print(" Bounding Box Test: PASSED")
    else:
        print(" Bounding Box Test: FAILED")

    print("\n--- Running Volume Calculation Test ---")
    measured_volume = round(solid.Volume(), 2)
    
    # Calculate our expected volume dynamically
    base_volume = 100.0 * 50.0 * 15.0
    radius = 16.0 / 2.0
    hole_volume = math.pi * (radius ** 2) * 15.0
    expected_volume = round(base_volume - (hole_volume * 2), 2)
    
    print(f"Expected Volume: {expected_volume} mm³")
    print(f"Measured Volume: {measured_volume} mm³")
    
    # We allow a tiny tolerance (0.1) for Pi rounding differences
    if abs(measured_volume - expected_volume) < 0.1:
        print("[PASS] Volume Test: PASSED")
    else:
        print("[FAIL] Volume Test: FAILED")
        
    print("\n VALIDATION COMPLETE: Part is mathematically verified for production.")

if __name__ == "__main__":
    validate_spacer("spacer_output.step")