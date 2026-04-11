"""
Image OCR to STEP File Converter

This module extracts dimensions and geometry from datasheet images using OCR
and converts them to 3D STEP files.
"""

import cv2
import numpy as np
import re
from pathlib import Path
from typing import Dict, List, Tuple, Optional
from datasheet_to_step import DatasheetToSTEP, create_from_datasheet
import json

try:
    import pytesseract
    TESSERACT_AVAILABLE = True
except ImportError:
    TESSERACT_AVAILABLE = False


class ImageToSTEP:
    """
    Extract dimensions from datasheet images and create 3D STEP files.
    """
    
    def __init__(self, image_path: str):
        """
        Initialize with an image file.
        
        Args:
            image_path: Path to the datasheet image
        """
        self.image_path = image_path
        self.image = cv2.imread(image_path)
        if self.image is None:
            raise ValueError(f"Could not load image: {image_path}")
        self.extracted_data = {}
    
    def preprocess_image(self) -> np.ndarray:
        """
        Preprocess image for better OCR results.
        
        Returns:
            Preprocessed image
        """
        # Convert to grayscale
        gray = cv2.cvtColor(self.image, cv2.COLOR_BGR2GRAY)
        
        # Apply thresholding
        _, thresh = cv2.threshold(gray, 127, 255, cv2.THRESH_BINARY)
        
        # Denoise
        denoised = cv2.fastNlMeansDenoising(thresh, None, 10, 7, 21)
        
        return denoised
    
    def extract_text(self, image: Optional[np.ndarray] = None) -> str:
        """
        Extract text from image using OCR.
        
        Args:
            image: Optional preprocessed image
        
        Returns:
            Extracted text
        """
        if not TESSERACT_AVAILABLE:
            raise ImportError("pytesseract is required. Install with: pip install pytesseract")
        
        if image is None:
            image = self.preprocess_image()
        
        # Use OCR to extract text
        text = pytesseract.image_to_string(image, config='--psm 6')
        return text
    
    def parse_dimensions(self, text: str) -> Dict:
        """
        Parse dimensions from OCR text using regex patterns.
        
        Args:
            text: OCR extracted text
        
        Returns:
            Dictionary with parsed dimensions
        """
        dimensions = {
            "width": None,
            "height": None,
            "thickness": 1.6,  # Default PCB thickness in mm
            "holes": [],
            "units": "mils"  # Default to mils (1 mil = 0.0254 mm)
        }
        
        # Pattern for finding numbers with units (e.g., "2755.91 mils", "100.00mm")
        dimension_pattern = r'(\d+\.?\d*)\s*(mils?|mm|cm|inches?|in|"|\')?'
        
        # Find all dimension values
        matches = re.finditer(dimension_pattern, text, re.IGNORECASE)
        values = []
        for match in matches:
            value = float(match.group(1))
            unit = match.group(2).lower() if match.group(2) else "mils"
            values.append({"value": value, "unit": unit})
        
        # Pattern for finding hole diameters
        hole_pattern = r'(?:hole|diameter|dia|d)[\s:]*(\d+\.?\d*)\s*(mils?|mm)?'
        hole_matches = re.finditer(hole_pattern, text, re.IGNORECASE)
        
        holes = []
        for match in hole_matches:
            diameter = float(match.group(1))
            unit = match.group(2).lower() if match.group(2) else "mils"
            holes.append({"diameter": diameter, "unit": unit})
        
        dimensions["holes"] = holes
        
        # Try to find overall dimensions (largest values are usually board dimensions)
        if values:
            numeric_values = [v["value"] for v in values if v["value"] > 100]
            if len(numeric_values) >= 2:
                numeric_values.sort(reverse=True)
                dimensions["width"] = numeric_values[1] if len(numeric_values) > 1 else numeric_values[0]
                dimensions["height"] = numeric_values[0]
        
        return dimensions
    
    def convert_units(self, value: float, from_unit: str, to_unit: str = "mm") -> float:
        """
        Convert between units.
        
        Args:
            value: Value to convert
            from_unit: Source unit (mils, mm, cm, inches)
            to_unit: Target unit (default: mm)
        
        Returns:
            Converted value
        """
        # Convert to mm first
        unit_to_mm = {
            "mils": 0.0254,
            "mil": 0.0254,
            "mm": 1.0,
            "cm": 10.0,
            "inches": 25.4,
            "inch": 25.4,
            "in": 25.4,
            '"': 25.4,
            "'": 304.8  # feet to mm (unlikely but handle it)
        }
        
        from_unit_lower = from_unit.lower()
        if from_unit_lower not in unit_to_mm:
            # Default to mils if unknown
            from_unit_lower = "mils"
        
        value_mm = value * unit_to_mm[from_unit_lower]
        
        # Convert from mm to target unit
        if to_unit == "mm":
            return value_mm
        elif to_unit == "mils":
            return value_mm / 0.0254
        elif to_unit == "cm":
            return value_mm / 10.0
        elif to_unit == "inches":
            return value_mm / 25.4
        else:
            return value_mm
    
    def create_step_from_image(self, output_file: str, 
                              manual_dimensions: Optional[Dict] = None) -> None:
        """
        Create STEP file from image, with optional manual dimension override.
        
        Args:
            output_file: Output STEP file path
            manual_dimensions: Optional manual dimension dictionary to override OCR
        """
        if manual_dimensions:
            # Use provided dimensions directly
            self.extracted_data = manual_dimensions
        else:
            # Extract dimensions using OCR
            print("Extracting text from image...")
            text = self.extract_text()
            print(f"Extracted text: {text[:500]}...")  # Print first 500 chars
            
            print("Parsing dimensions...")
            self.extracted_data = self.parse_dimensions(text)
        
        # Convert to JSON format and create STEP
        json_data = self._convert_to_json_format()
        create_from_datasheet(json_data, output_file)
    
    def _convert_to_json_format(self) -> Dict:
        """
        Convert extracted data to JSON format for STEP generation.
        
        Returns:
            Dictionary in JSON format
        """
        data = {
            "parts": [],
            "holes": []
        }
        
        # Get dimensions
        width = self.extracted_data.get("width")
        height = self.extracted_data.get("height")
        thickness = self.extracted_data.get("thickness", 1.6)
        units = self.extracted_data.get("units", "mils")
        
        if width and height:
            # Convert to mm if needed
            if units != "mm":
                width_mm = self.convert_units(width, units, "mm")
                height_mm = self.convert_units(height, units, "mm")
            else:
                width_mm = width
                height_mm = height
            
            # Create main board
            data["parts"].append({
                "shape": "rectangle",
                "width": width_mm,
                "height": height_mm,
                "depth": thickness,
                "center": [0, 0]
            })
        
        # Add holes
        holes_data = self.extracted_data.get("holes", [])
        for hole in holes_data:
            diameter = hole.get("diameter", 0)
            unit = hole.get("unit", units)
            center = hole.get("center", [0, 0])
            
            # Convert to mm
            if unit != "mm":
                diameter_mm = self.convert_units(diameter, unit, "mm")
            else:
                diameter_mm = diameter
            
            # Convert center position if needed
            if isinstance(center, list) and len(center) == 2:
                if unit != "mm":
                    center_x = self.convert_units(center[0], unit, "mm")
                    center_y = self.convert_units(center[1], unit, "mm")
                    # Adjust to center coordinate system
                    if width and height:
                        center_x = center_x - (width_mm / 2)
                        center_y = center_y - (height_mm / 2)
                else:
                    center_x = center[0]
                    center_y = center[1]
            else:
                center_x = 0
                center_y = 0
            
            data["holes"].append({
                "diameter": diameter_mm,
                "center": [center_x, center_y],
                "depth": None  # Through hole
            })
        
        return data


def create_nucleo144_board(output_file: str = "nucleo144_board.step"):
    """
    Create 3D model of Nucleo-144 board based on provided dimensions.
    
    From the mechanical drawing:
    - Board size: 2755.91 mils (width) x 5249.61 mils (height)
    - Mounting holes:
      - Top-left: 149.65 mils from edges, diameter 150.00 mils
      - Top-right: 149.65 mils from edges, diameter 100.98 mils
      - Bottom-left: 149.65 mils from left, 499.95 mils from bottom, diameter ~150.00 mils
      - Bottom-right: 149.65 mils from right, 499.95 mils from bottom, diameter ~100.98 mils
    - PCB thickness: typically 1.6mm
    
    Args:
        output_file: Output STEP file path
    """
    # Convert mils to mm (1 mil = 0.0254 mm)
    MIL_TO_MM = 0.0254
    
    # Board dimensions
    board_width_mils = 2755.91
    board_height_mils = 5249.61
    board_width_mm = board_width_mils * MIL_TO_MM
    board_height_mm = board_height_mils * MIL_TO_MM
    pcb_thickness_mm = 1.6
    
    # Mounting hole positions and diameters
    holes = [
        {
            # Top-left hole
            "diameter": 150.00 * MIL_TO_MM,
            "center": [
                (149.65 * MIL_TO_MM) - (board_width_mm / 2),  # X: offset from left, centered
                (board_height_mm / 2) - (149.65 * MIL_TO_MM)  # Y: from top
            ],
            "depth": None
        },
        {
            # Top-right hole
            "diameter": 100.98 * MIL_TO_MM,
            "center": [
                (board_width_mm / 2) - (149.65 * MIL_TO_MM),  # X: from right edge
                (board_height_mm / 2) - (149.65 * MIL_TO_MM)  # Y: from top
            ],
            "depth": None
        },
        {
            # Bottom-left hole
            "diameter": 150.00 * MIL_TO_MM,
            "center": [
                (149.65 * MIL_TO_MM) - (board_width_mm / 2),  # X: from left
                -(board_height_mm / 2) + (499.95 * MIL_TO_MM)  # Y: from bottom
            ],
            "depth": None
        },
        {
            # Bottom-right hole
            "diameter": 100.98 * MIL_TO_MM,
            "center": [
                (board_width_mm / 2) - (149.65 * MIL_TO_MM),  # X: from right
                -(board_height_mm / 2) + (499.95 * MIL_TO_MM)  # Y: from bottom
            ],
            "depth": None
        }
    ]
    
    # Create the board
    json_data = {
        "description": "Nucleo-144 Development Board",
        "parts": [
            {
                "shape": "rectangle",
                "width": board_width_mm,
                "height": board_height_mm,
                "depth": pcb_thickness_mm,
                "center": [0, 0]
            }
        ],
        "holes": holes
    }
    
    print(f"Creating Nucleo-144 board model...")
    print(f"Board size: {board_width_mm:.2f}mm x {board_height_mm:.2f}mm x {pcb_thickness_mm}mm")
    print(f"Number of mounting holes: {len(holes)}")
    
    create_from_datasheet(json_data, output_file)


if __name__ == "__main__":
    # Example: Create Nucleo-144 board directly from known dimensions
    print("=" * 60)
    print("Creating Nucleo-144 Board 3D Model")
    print("=" * 60)
    
    create_nucleo144_board("nucleo144_board.step")
    
    print("\n" + "=" * 60)
    print("Board model created successfully!")
    print("=" * 60)

