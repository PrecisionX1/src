# pyrefly: ignore [missing-import]
from pydantic import BaseModel, Field
from typing import List, Literal, Optional

class BlockDimensions(BaseModel):
    length: Optional[float] = Field(None, description="Overall length of the part in mm.")
    width: Optional[float] = Field(None, description="Overall width of the part in mm.")
    thickness: Optional[float] = Field(None, description="Overall thickness or height of the part in mm.")

class Coordinate(BaseModel):
    x: Optional[float] = Field(None, description="The X coordinate in mm. Leave as null if not specified.")
    y: Optional[float] = Field(None, description="The Y coordinate in mm. Leave as null if not specified.")

class HoleFeature(BaseModel):
    type: Literal["hole"]
    diameter: float = Field(..., description="Diameter of the hole in mm.")
    tolerance: str = Field(default="standard")
    depth: str = Field(default="through")
    count: int = Field(default=1)
    coordinates: Optional[List[Coordinate]] = Field(None, description="ONLY provide coordinates if explicitly stated. Otherwise, leave as null.")

class PartMetadata(BaseModel):
    part_name: str
    material: Optional[str] = Field(None, description="Material type. Leave as null if not explicitly mentioned.")
    surface_treatment: str = Field(default="None")

class SpacerPart(BaseModel):
    part_metadata: PartMetadata
    dimensions: BlockDimensions 
    geometry_features: List[HoleFeature]