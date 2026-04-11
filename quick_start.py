"""
Quick Start Example: Convert datasheet to STEP file

This script demonstrates how to use the datasheet_to_step module
to create 3D STEP files from 2D dimension data.
"""

from datasheet_to_step import DatasheetToSTEP, create_from_datasheet
import json

def example_simple_part():
    """Create a simple rectangular part with holes."""
    print("Creating a simple mounting plate...")
    
    converter = DatasheetToSTEP()
    
    # Create base plate: 100mm x 80mm x 5mm
    converter.create_rectangle(width=100, height=80, depth=5)
    
    # Add mounting holes at corners
    corner_offset = 10
    converter.add_hole(diameter=6, center=(corner_offset, corner_offset))
    converter.add_hole(diameter=6, center=(-corner_offset, corner_offset))
    converter.add_hole(diameter=6, center=(corner_offset, -corner_offset))
    converter.add_hole(diameter=6, center=(-corner_offset, -corner_offset))
    
    # Export to STEP
    converter.export_step("mounting_plate.step")
    print("✓ Mounting plate created!")


def example_from_json():
    """Create a part from JSON datasheet file."""
    print("\nCreating part from JSON datasheet...")
    
    # Use the example JSON file
    create_from_datasheet("example_datasheet.json", "output_from_json.step")
    print("✓ Part created from JSON!")


def example_custom_part():
    """Create a custom part with multiple features."""
    print("\nCreating custom multi-feature part...")
    
    # Main body
    converter = DatasheetToSTEP()
    converter.create_rectangle(width=50, height=50, depth=20)
    
    # Add a cylindrical boss
    boss = DatasheetToSTEP()
    boss.create_circle(diameter=15, depth=10, center=(0, 0))
    # Position it on top of main body (Z offset handled automatically in combine)
    converter.combine(boss, operation="union")
    
    # Add a through hole
    converter.add_hole(diameter=8, center=(0, 0))
    
    # Export
    converter.export_step("custom_part.step")
    print("✓ Custom part created!")


if __name__ == "__main__":
    print("=" * 50)
    print("2D Datasheet to STEP File Converter")
    print("=" * 50)
    
    try:
        example_simple_part()
        example_from_json()
        example_custom_part()
        
        print("\n" + "=" * 50)
        print("All examples completed successfully!")
        print("Check the generated .step files")
        print("=" * 50)
        
    except ImportError as e:
        print(f"\n❌ Error: {e}")
        print("\nPlease install required dependencies:")
        print("  pip install -r requirements.txt")
        print("\nFor CadQuery, you may also need:")
        print("  pip install cadquery")
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()

