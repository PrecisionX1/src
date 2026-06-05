# pyrefly: ignore [missing-import]
from pydantic import BaseModel, Field
from typing import List, Literal, Optional

class Coordinate(BaseModel):
    # Allowing X and Y to be None if not specified
    x: Optional[float] = Field(None, description="The X coordinate in mm. Leave as null if not specified.")
    y: Optional[float] = Field(None, description="The Y coordinate in mm. Leave as null if not specified.")

class HoleFeature(BaseModel):
    type: Literal["hole"]
    diameter: float = Field(..., description="Diameter of the hole in mm.")
    tolerance: str = Field(default="standard")
    depth: str = Field(default="through")
    count: int = Field(default=1)
    # The list can be empty or coordinates can be null
    coordinates: Optional[List[Coordinate]] = Field(None, description="ONLY provide coordinates if explicitly stated. Otherwise, leave as null.")

class PartMetadata(BaseModel):
    part_name: str
    material: Optional[str] = Field(None, description="Material type. Leave as null if not explicitly mentioned.")
    surface_treatment: str = Field(default="None")

class SpacerPart(BaseModel):
    part_metadata: PartMetadata
    geometry_features: List[HoleFeature]