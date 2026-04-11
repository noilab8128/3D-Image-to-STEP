# Input File Format Guide

## Supported Format: JSON

The project currently supports **JSON files** as input. Create a JSON file containing your 2D datasheet dimensions.

## Usage

```python
from datasheet_to_step import create_from_datasheet

create_from_datasheet("my_datasheet.json", "output.step")
```

## JSON Structure

### Simple Single Part

```json
{
    "shape": "rectangle",
    "width": 50,
    "height": 30,
    "depth": 10,
    "center": [0, 0]
}
```

### Complex Part with Multiple Shapes and Holes

```json
{
    "description": "Optional description",
    "parts": [
        {
            "shape": "rectangle",
            "width": 100,
            "height": 80,
            "depth": 5,
            "center": [0, 0]
        }
    ],
    "holes": [
        {
            "diameter": 6,
            "center": [10, 10],
            "depth": null
        }
    ]
}
```

## Supported Shapes

### 1. Rectangle
```json
{
    "shape": "rectangle",
    "width": 50,        // Width in X direction
    "height": 30,       // Height in Y direction
    "depth": 10,        // Extrusion depth (Z)
    "center": [0, 0]    // Optional: center position [x, y]
}
```

### 2. Circle
```json
{
    "shape": "circle",
    "diameter": 25,     // Circle diameter
    "depth": 20,        // Extrusion depth (Z)
    "center": [0, 0]    // Optional: center position [x, y]
}
```

### 3. Polygon
```json
{
    "shape": "polygon",
    "vertices": [       // List of [x, y] coordinates
        [0, 0],
        [10, 0],
        [10, 5],
        [0, 5]
    ],
    "depth": 15         // Extrusion depth (Z)
}
```

## Holes

```json
{
    "diameter": 6,          // Hole diameter
    "center": [10, 10],    // Hole position [x, y]
    "depth": null          // null = through hole, or number for blind hole
}
```

## Example Files

- `example_datasheet.json` - Complete example with multiple parts and holes

