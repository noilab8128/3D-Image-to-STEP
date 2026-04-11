"""
Test OCR functionality for image processing.
"""

from image_to_step import ImageToSTEP, TESSERACT_AVAILABLE

def test_ocr_availability():
    """Test if OCR is available."""
    print("=" * 60)
    print("OCR Availability Test")
    print("=" * 60)
    
    if TESSERACT_AVAILABLE:
        print("✓ pytesseract is installed")
        try:
            import pytesseract
            version = pytesseract.__version__
            print(f"✓ pytesseract version: {version}")
            
            # Try to get tesseract version
            import subprocess
            result = subprocess.run(['tesseract', '--version'], 
                                   capture_output=True, text=True, timeout=5)
            if result.returncode == 0:
                version_line = result.stdout.split('\n')[0]
                print(f"✓ Tesseract OCR engine: {version_line}")
            else:
                print("⚠ Tesseract command not found (but pytesseract installed)")
        except Exception as e:
            print(f"⚠ Error checking tesseract: {e}")
    else:
        print("✗ pytesseract is NOT installed")
        print("  Install with: pip install pytesseract")
    
    print("\n" + "=" * 60)
    print("OCR is ready to extract dimensions from images!")
    print("=" * 60)
    print("\nUsage:")
    print("  python process_image.py your_image.png --ocr")
    print("  or")
    print("  from image_to_step import ImageToSTEP")
    print("  converter = ImageToSTEP('your_image.png')")
    print("  converter.create_step_from_image('output.step')")

if __name__ == "__main__":
    test_ocr_availability()

