# pyrefly: ignore [missing-import]
from pydantic import BaseModel, Field
from typing import List, Literal

class Coordinate(BaseModel):
    x: float = Field(..., description="The X coordinate in millimeters.")
    y: float = Field(..., description="The Y coordinate in millimeters.")

class HoleFeature(BaseModel):
    type: Literal["hole"]
    diameter: float = Field(..., description="Diameter of the hole in millimeters as a decimal.")
    tolerance: str = Field(default="standard", description="Machining tolerance, e.g., 'H7' or 'standard'.")
    depth: str = Field(..., description="Depth of the hole, e.g., 'through' or a millimeter value.")
    count: int = Field(..., description="Total number of holes matching this exact specification.")
    coordinates: List[Coordinate] = Field(..., description="List of X/Y coordinates for each hole.")

class PartMetadata(BaseModel):
    part_name: str
    material: str = Field(..., description="Exact material specification, e.g., 'SS400' or '316L'.")
    surface_treatment: str = Field(default="None")

class SpacerPart(BaseModel):
    part_metadata: PartMetadata
    geometry_features: List[HoleFeature]    