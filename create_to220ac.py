"""
Create 3D model of TO-220AC semiconductor package from datasheet.

Based on the mechanical dimensions table:
- All dimensions in millimeters
- Using typical values for the model
"""

from datasheet_to_step import DatasheetToSTEP, create_from_datasheet
import cadquery as cq


def create_to220ac_package(output_file: str = "to220ac_package.step"):
    """
    Create 3D model of TO-220AC package.
    
    Dimensions from datasheet (typical values in mm):
    - A: 4.70 (overall thickness)
    - A1: 1.27 (heat sink tab thickness)
    - A2: 2.69 (lower body thickness)
    - D: 14.94 (overall height)
    - D1: 8.07 (lower body height)
    - E: 10.16 (top width)
    - E1: 10.18 (main body width)
    - e1: 5.08 (lead spacing)
    - H1: 6.24 (heat sink tab height)
    - L: 13.86 (lead length)
    - L1: 3.80 (lead length to bend)
    - b: 0.81 (lead width)
    - b1: 1.27 (lead width at body)
    - c: 0.38 (lead thickness)
    - ΦP: 3.84 (mounting hole diameter)
    - Q: 2.74 (distance from top to hole center)
    - θ1: 5° (angle)
    - θ2: 4° (angle)
    - θ3: 4° (angle)
    """
    
    # Typical dimensions in mm
    A = 4.70      # Overall thickness
    A1 = 1.27     # Heat sink tab thickness
    A2 = 2.69     # Lower body thickness
    D = 14.94     # Overall height
    D1 = 8.07     # Lower body height
    E = 10.16     # Top width
    E1 = 10.18    # Main body width
    e1 = 5.08     # Lead spacing (center to center)
    H1 = 6.24     # Heat sink tab height
    L = 13.86     # Lead length
    L1 = 3.80     # Lead length to bend
    b = 0.81      # Lead width
    b1 = 1.27     # Lead width at body
    c = 0.38      # Lead thickness
    PhiP = 3.84   # Mounting hole diameter
    Q = 2.74      # Distance from top to hole center
    
    print("Creating TO-220AC package model...")
    print(f"Body dimensions: {E1}mm × {D}mm × {A}mm")
    print(f"Heat sink tab: {H1}mm height, {A1}mm thick")
    print(f"Mounting hole: {PhiP}mm diameter")
    print(f"Leads: {e1}mm spacing, {L}mm length")
    
    # Create main body (rectangular base)
    main_body = (cq.Workplane("XY")
                .rect(E1, D, centered=True)
                .extrude(A))
    
    # Create heat sink tab (extends upward from main body)
    # Tab width is slightly less than body, positioned at center
    tab_width = E - 2  # Approximate
    tab = (cq.Workplane("XY")
          .moveTo(0, D/2 - Q)  # Position tab at top
          .rect(tab_width, H1, centered=True)
          .extrude(A1))
    
    # Combine body and tab
    package = main_body.union(tab)
    
    # Add mounting hole through the tab
    hole_z = A1 / 2  # Center of tab thickness
    package = (package
              .faces(">Z")
              .workplane()
              .center(0, D/2 - Q)  # Position hole in tab center
              .circle(PhiP / 2)
              .cutThruAll())
    
    # Create leads (two pins)
    # Lead 1 (left/negative lead typically)
    lead1_x = -e1 / 2
    lead1 = (cq.Workplane("XY")
            .moveTo(lead1_x, -D/2)  # Start at bottom of body
            .rect(b, c, centered=True)
            .extrude(-L))  # Extend downward
    
    # Lead 2 (right/positive lead typically)
    lead2_x = e1 / 2
    lead2 = (cq.Workplane("XY")
            .moveTo(lead2_x, -D/2)  # Start at bottom of body
            .rect(b, c, centered=True)
            .extrude(-L))  # Extend downward
    
    # Combine package with leads
    final_model = package.union(lead1).union(lead2)
    
    # Export to STEP
    cq.exporters.export(final_model, output_file)
    print(f"\n✓ TO-220AC package model created: {output_file}")
    
    return final_model


def create_to220ac_simplified(output_file: str = "to220ac_simplified.step"):
    """
    Create a simplified TO-220AC model using the basic DatasheetToSTEP class.
    This version focuses on the main features without fine details.
    """
    # Typical dimensions in mm
    E1 = 10.18    # Main body width
    D = 14.94     # Overall height
    A = 4.70      # Overall thickness
    PhiP = 3.84   # Mounting hole diameter
    Q = 2.74      # Distance from top to hole center
    e1 = 5.08     # Lead spacing
    b = 0.81      # Lead width
    L = 13.86     # Lead length
    c = 0.38      # Lead thickness
    
    print("Creating simplified TO-220AC package model...")
    
    # Create main body
    converter = DatasheetToSTEP()
    converter.create_rectangle(width=E1, height=D, depth=A)
    
    # Add mounting hole (positioned in the heat sink tab area)
    hole_y = (D / 2) - Q  # Distance from center to hole
    converter.add_hole(diameter=PhiP, center=(0, hole_y))
    
    # Note: For a full model with leads and heat sink tab, we'd need more complex operations
    # This simplified version focuses on the main body and mounting hole
    
    converter.export_step(output_file)
    print(f"\n✓ Simplified TO-220AC model created: {output_file}")


if __name__ == "__main__":
    print("=" * 60)
    print("Creating TO-220AC Package 3D Model")
    print("=" * 60)
    
    # Create detailed model
    try:
        create_to220ac_package("to220ac_detailed.step")
    except Exception as e:
        print(f"Error creating detailed model: {e}")
        print("Creating simplified model instead...")
        create_to220ac_simplified("to220ac_simplified.step")
    else:
        # Also create simplified version
        print("\n" + "-" * 60)
        create_to220ac_simplified("to220ac_simplified.step")
    
    print("\n" + "=" * 60)
    print("TO-220AC models created successfully!")
    print("=" * 60)

