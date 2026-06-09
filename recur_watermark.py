#!/usr/bin/env python
"""
Recursively add watermark to all PDF files in a folder and its subfolders.
The original PDF files are replaced with watermarked versions.
"""
import os
import sys
from io import BytesIO
from pypdf import PdfWriter, PdfReader
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

# Register Space Grotesk fonts with different weights
font_dir = os.path.join(os.path.dirname(__file__), 'fonts')
font_weights = {
    'Light': 'SpaceGrotesk-Light.ttf',
    'Regular': 'SpaceGrotesk-Regular.ttf',
    'Medium': 'SpaceGrotesk-Medium.ttf',
    'SemiBold': 'SpaceGrotesk-SemiBold.ttf',
    'Bold': 'SpaceGrotesk-Bold.ttf'
}

for weight_name, font_file in font_weights.items():
    font_path = os.path.join(font_dir, font_file)
    pdfmetrics.registerFont(TTFont(f'Space Grotesk {weight_name}', font_path))

# Font configuration
FONT_NAME = "Space Grotesk Medium"
FONT_SIZE = 170
COLOR = colors.grey
WATERMARK_ANGLE = 55  # degrees
WATERMARK_OPACITY = 0.06
WATERMARK_TEXT = "Roger Fan"

# Metadata key stamped onto watermarked PDFs so we can detect them later
WATERMARK_FLAG = "/Watermarked"

def is_watermarked(reader):
    """True if this PDF was already watermarked by us (checks metadata flag)."""
    meta = reader.metadata
    return bool(meta) and WATERMARK_FLAG in meta

def create_watermark(text):
    """Create a temporary watermark PDF page with diagonal text"""
    packet = BytesIO()
    c = canvas.Canvas(packet, pagesize=A4)

    c.setFillColor(COLOR, alpha=WATERMARK_OPACITY)
    c.setFont(FONT_NAME, FONT_SIZE)

    # Set coordinates and rotation
    c.saveState()
    c.translate(350, 400)  # Move origin to center of page
    c.rotate(WATERMARK_ANGLE)
    c.drawCentredString(0, 0, text)
    c.restoreState()

    c.save()
    packet.seek(0)
    return PdfReader(packet)

def add_watermark_inplace(pdf_path, watermark_text):
    """Add watermark to a PDF file and replace the original"""
    try:
        # Read original PDF
        reader = PdfReader(pdf_path)
        if is_watermarked(reader):
            print(f"• Skipped (already watermarked): {pdf_path}")
            return True

        # Create watermark
        watermark_pdf = create_watermark(watermark_text)
        watermark_page = watermark_pdf.pages[0]

        writer = PdfWriter()

        # Add watermark to each page
        for page in reader.pages:
            page.merge_page(watermark_page)
            writer.add_page(page)

        # Preserve original metadata and stamp our watermark flag
        if reader.metadata:
            writer.add_metadata(reader.metadata)
        writer.add_metadata({WATERMARK_FLAG: watermark_text})

        # Write to temporary file first
        temp_path = pdf_path + '.tmp'
        with open(temp_path, "wb") as f:
            writer.write(f)

        # Replace original file with watermarked version
        os.replace(temp_path, pdf_path)
        print(f"✓ Watermarked: {pdf_path}")
        return True

    except Exception as e:
        print(f"✗ Failed to process {pdf_path}: {e}")
        # Clean up temp file if it exists
        temp_path = pdf_path + '.tmp'
        if os.path.exists(temp_path):
            os.remove(temp_path)
        return False

def process_folder(folder_path, watermark_text):
    """Recursively process all PDF files in a folder"""
    if not os.path.isdir(folder_path):
        print(f"Error: '{folder_path}' is not a valid directory")
        return

    pdf_count = 0
    success_count = 0

    print(f"Processing folder: {folder_path}\n")

    # Walk through all subdirectories
    for root, dirs, files in os.walk(folder_path):
        for file in files:
            if file.lower().endswith('.pdf'):
                pdf_count += 1
                pdf_path = os.path.join(root, file)
                if add_watermark_inplace(pdf_path, watermark_text):
                    success_count += 1

    print(f"\n{'='*50}")
    print(f"Total PDFs found: {pdf_count}")
    print(f"Successfully processed: {success_count}")
    print(f"Failed: {pdf_count - success_count}")
    print(f"{'='*50}")

def main():
    if len(sys.argv) < 2:
        print("Usage: recur-watermark <folder_path> [watermark_text]")
        print("\nExample:")
        print("  recur-watermark ./pdfs")
        print("  recur-watermark ./pdfs \"CONFIDENTIAL\"")
        sys.exit(1)

    folder_path = sys.argv[1]
    watermark_text = sys.argv[2] if len(sys.argv) > 2 else WATERMARK_TEXT

    process_folder(folder_path, watermark_text)

if __name__ == "__main__":
    main()
