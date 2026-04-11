"""
Process datasheet image and create STEP file.

Usage:
    python process_image.py <image_file> [output_file]
    
Or for OCR:
    python process_image.py <image_file> --ocr [output_file]
"""

import sys
import argparse
from pathlib import Path
from image_to_step import ImageToSTEP, create_nucleo144_board


def main():
    parser = argparse.ArgumentParser(
        description="Convert datasheet image to STEP file"
    )
    parser.add_argument(
        "image_file",
        nargs="?",
        help="Path to datasheet image file"
    )
    parser.add_argument(
        "output_file",
        nargs="?",
        default=None,
        help="Output STEP file path (default: <image_name>.step)"
    )
    parser.add_argument(
        "--ocr",
        action="store_true",
        help="Use OCR to extract dimensions from image"
    )
    parser.add_argument(
        "--nucleo144",
        action="store_true",
        help="Create Nucleo-144 board (uses pre-defined dimensions)"
    )
    
    args = parser.parse_args()
    
    if args.nucleo144:
        # Create Nucleo-144 board from known dimensions
        output = args.output_file or "nucleo144_board.step"
        create_nucleo144_board(output)
        print(f"\n✓ Nucleo-144 board created: {output}")
        return
    
    if not args.image_file:
        parser.print_help()
        print("\nExamples:")
        print("  python process_image.py datasheet.png")
        print("  python process_image.py datasheet.png --ocr")
        print("  python process_image.py --nucleo144")
        return
    
    image_path = Path(args.image_file)
    if not image_path.exists():
        print(f"Error: Image file not found: {image_path}")
        return
    
    output_file = args.output_file or f"{image_path.stem}.step"
    
    try:
        if args.ocr:
            # Use OCR to extract dimensions
            print(f"Processing image with OCR: {image_path}")
            converter = ImageToSTEP(str(image_path))
            converter.create_step_from_image(output_file)
            print(f"\n✓ STEP file created: {output_file}")
        else:
            print("Note: OCR not enabled. Use --ocr flag to extract dimensions from image.")
            print("For now, creating Nucleo-144 board as example...")
            create_nucleo144_board(output_file)
            print(f"\n✓ Example board created: {output_file}")
    
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()

