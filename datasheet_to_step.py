"""
2D Datasheet to STEP File Converter

This module converts 2D dimension and shape data from datasheets into 3D STEP files.
It supports various common geometric shapes and extrusions.
"""

import cadquery as cq
from pathlib import Path
from typing import Dict, List, Tuple, Optional, Union
import json


class DatasheetToSTEP:
    """
    Main class for converting 2D datasheet dimensions to 3D STEP files.
    """
    
    def __init__(self):
        self.workplane = None
        self.current_object = None
    
    def create_rectangle(self, width: float, height: float, depth: float, 
                        center: Tuple[float, float] = (0, 0)) -> 'DatasheetToSTEP':
        """
        Create a rectangular prism from dimensions.
        
        Args:
            width: Width in X direction
            height: Height in Y direction
            depth: Depth in Z direction (extrusion)
            center: Center point (x, y) for the base
        
        Returns:
            Self for method chaining
        """
        self.workplane = cq.Workplane("XY")
        self.current_object = (self.workplane
                              .moveTo(center[0], center[1])
                              .rect(width, height, centered=True)
                              .extrude(depth))
        return self
    
    def create_circle(self, diameter: float, depth: float, 
                     center: Tuple[float, float] = (0, 0)) -> 'DatasheetToSTEP':
        """
        Create a cylindrical object from diameter and depth.
        
        Args:
            diameter: Diameter of the circle
            depth: Height/extrusion depth
            center: Center point (x, y) for the base
        
        Returns:
            Self for method chaining
        """
        self.workplane = cq.Workplane("XY")
        self.current_object = (self.workplane
                              .moveTo(center[0], center[1])
                              .circle(diameter / 2)
                              .extrude(depth))
        return self
    
    def create_polygon(self, vertices: List[Tuple[float, float]], 
                      depth: float) -> 'DatasheetToSTEP':
        """
        Create a polygonal prism from vertex coordinates.
        
        Args:
            vertices: List of (x, y) tuples defining the polygon
            depth: Extrusion depth
        
        Returns:
            Self for method chaining
        """
        self.workplane = cq.Workplane("XY")
        # Convert vertices to points and create polyline
        points = [(v[0], v[1]) for v in vertices]
        # Ensure polygon is closed
        if points[0] != points[-1]:
            points.append(points[0])
        self.current_object = (self.workplane
                              .polyline(points)
                              .close()
                              .extrude(depth))
        return self
    
    def create_from_dimensions(self, dimensions: Dict) -> 'DatasheetToSTEP':
        """
        Create 3D object from a dimension dictionary.
        
        Supported dimension formats:
        - {"shape": "rectangle", "width": 10, "height": 5, "depth": 3}
        - {"shape": "circle", "diameter": 10, "depth": 3}
        - {"shape": "polygon", "vertices": [(0,0), (5,0), (5,3), (0,3)], "depth": 2}
        
        Args:
            dimensions: Dictionary containing shape type and dimensions
        
        Returns:
            Self for method chaining
        """
        shape = dimensions.get("shape", "").lower()
        
        if shape == "rectangle":
            return self.create_rectangle(
                dimensions.get("width", 0),
                dimensions.get("height", 0),
                dimensions.get("depth", 0),
                dimensions.get("center", (0, 0))
            )
        elif shape == "circle":
            return self.create_circle(
                dimensions.get("diameter", 0),
                dimensions.get("depth", 0),
                dimensions.get("center", (0, 0))
            )
        elif shape == "polygon":
            return self.create_polygon(
                dimensions.get("vertices", []),
                dimensions.get("depth", 0)
            )
        else:
            raise ValueError(f"Unsupported shape: {shape}")
    
    def add_hole(self, diameter: float, depth: Optional[float] = None, 
                 center: Tuple[float, float] = (0, 0)) -> 'DatasheetToSTEP':
        """
        Add a hole to the current object.
        
        Args:
            diameter: Hole diameter
            depth: Hole depth (None = through hole)
            center: Center position (x, y) for the hole
        
        Returns:
            Self for method chaining
        """
        if self.current_object is None:
            raise ValueError("No object to add hole to. Create an object first.")
        
        # Use CadQuery's built-in hole cutting on the top face
        if depth is None:
            # Through hole
            self.current_object = (self.current_object
                                  .faces(">Z")
                                  .workplane()
                                  .center(center[0], center[1])
                                  .circle(diameter / 2)
                                  .cutThruAll())
        else:
            # Blind hole
            self.current_object = (self.current_object
                                  .faces(">Z")
                                  .workplane()
                                  .center(center[0], center[1])
                                  .circle(diameter / 2)
                                  .cutBlind(-depth))
        
        return self
    
    def combine(self, other: 'DatasheetToSTEP', operation: str = "union") -> 'DatasheetToSTEP':
        """
        Combine with another DatasheetToSTEP object.
        
        Args:
            other: Another DatasheetToSTEP object to combine
            operation: "union", "subtract", or "intersect"
        
        Returns:
            Self for method chaining
        """
        if self.current_object is None or other.current_object is None:
            raise ValueError("Both objects must exist to combine")
        
        if operation == "union":
            self.current_object = self.current_object.union(other.current_object)
        elif operation == "subtract":
            self.current_object = self.current_object - other.current_object
        elif operation == "intersect":
            self.current_object = self.current_object.intersect(other.current_object)
        else:
            raise ValueError(f"Unsupported operation: {operation}")
        
        return self
    
    def export_step(self, filename: str) -> None:
        """
        Export the current object to a STEP file.
        
        Args:
            filename: Output STEP file path
        """
        if self.current_object is None:
            raise ValueError("No object to export. Create an object first.")
        
        cq.exporters.export(self.current_object, filename)
        print(f"STEP file exported to: {filename}")
    
    def get_object(self):
        """
        Get the current CadQuery object.
        
        Returns:
            Current CadQuery object
        """
        return self.current_object


def parse_datasheet_json(json_file: str) -> List[Dict]:
    """
    Parse a JSON file containing datasheet dimensions.
    
    JSON format example:
    {
        "parts": [
            {
                "shape": "rectangle",
                "width": 50,
                "height": 30,
                "depth": 10,
                "center": [0, 0]
            },
            {
                "shape": "circle",
                "diameter": 20,
                "depth": 10,
                "center": [25, 15]
            }
        ],
        "holes": [
            {
                "diameter": 5,
                "center": [10, 10]
            }
        ]
    }
    
    Args:
        json_file: Path to JSON file
    
    Returns:
        List of dimension dictionaries
    """
    with open(json_file, 'r') as f:
        data = json.load(f)
    return data


def create_from_datasheet(datasheet_data: Union[str, Dict], output_file: str) -> None:
    """
    Create STEP file from datasheet data (JSON file or dictionary).
    
    Args:
        datasheet_data: Path to JSON file or dictionary with dimensions
        output_file: Output STEP file path
    """
    # Load data if it's a file path
    if isinstance(datasheet_data, str):
        data = parse_datasheet_json(datasheet_data)
    else:
        data = datasheet_data
    
    converter = DatasheetToSTEP()
    
    # Create main part
    if "parts" in data and len(data["parts"]) > 0:
        # Use first part as base
        converter.create_from_dimensions(data["parts"][0])
        
        # Add additional parts
        for part in data["parts"][1:]:
            part_obj = DatasheetToSTEP()
            part_obj.create_from_dimensions(part)
            converter.combine(part_obj, operation=data.get("operation", "union"))
    elif "shape" in data:
        # Single part
        converter.create_from_dimensions(data)
    else:
        raise ValueError("Invalid datasheet data format")
    
    # Add holes if specified
    if "holes" in data:
        for hole in data["holes"]:
            converter.add_hole(
                hole.get("diameter", 0),
                hole.get("depth", None),
                tuple(hole.get("center", (0, 0)))
            )
    
    # Export to STEP
    converter.export_step(output_file)


# Example usage
if __name__ == "__main__":
    # Example 1: Simple rectangular part
    print("Creating example: Simple rectangular part")
    converter1 = DatasheetToSTEP()
    converter1.create_rectangle(width=50, height=30, depth=10)
    converter1.add_hole(diameter=5, center=(10, 10))
    converter1.export_step("example_rectangle.step")
    
    # Example 2: From dimension dictionary
    print("\nCreating example: From dimension dictionary")
    dimensions = {
        "shape": "rectangle",
        "width": 40,
        "height": 20,
        "depth": 15
    }
    converter2 = DatasheetToSTEP()
    converter2.create_from_dimensions(dimensions)
    converter2.export_step("example_from_dict.step")
    
    # Example 3: Cylindrical part
    print("\nCreating example: Cylindrical part")
    converter3 = DatasheetToSTEP()
    converter3.create_circle(diameter=25, depth=20)
    converter3.export_step("example_cylinder.step")
    
    # Example 4: From JSON structure
    print("\nCreating example: From JSON structure")
    json_data = {
        "parts": [
            {
                "shape": "rectangle",
                "width": 60,
                "height": 40,
                "depth": 12,
                "center": [0, 0]
            }
        ],
        "holes": [
            {"diameter": 6, "center": [15, 10], "depth": None},
            {"diameter": 6, "center": [-15, 10], "depth": None},
            {"diameter": 6, "center": [15, -10], "depth": None},
            {"diameter": 6, "center": [-15, -10], "depth": None}
        ]
    }
    create_from_datasheet(json_data, "example_from_json.step")
    
    print("\nAll examples created successfully!")

