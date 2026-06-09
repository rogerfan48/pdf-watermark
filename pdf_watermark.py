#!/usr/bin/env python
"""
Add watermark to PDF files using custom Space Grotesk font.
Processes all PDF files in the ./pdfs folder and adds a diagonal watermark.
"""
import os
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
FONT_NAME = "Space Grotesk Medium"  # Options: Light, Regular, Medium, SemiBold, Bold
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

    # Set coordinates and rotation (centered at 45 degrees)
    c.saveState()
    c.translate(350, 400)  # Move origin to center of page
    c.rotate(WATERMARK_ANGLE)
    c.drawCentredString(0, 0, text)
    c.restoreState()

    c.save()
    packet.seek(0)
    return PdfReader(packet)

def add_watermark(input_pdf, output_pdf, watermark_text):
    """Add watermark to all pages of a PDF file. Skips already-watermarked files."""
    reader = PdfReader(input_pdf)
    if is_watermarked(reader):
        print(f"Skipped (already watermarked): {input_pdf}")
        return

    watermark_pdf = create_watermark(watermark_text)
    watermark_page = watermark_pdf.pages[0]

    writer = PdfWriter()
    for page in reader.pages:
        # Merge watermark onto current page
        page.merge_page(watermark_page)
        writer.add_page(page)

    # Preserve original metadata and stamp our watermark flag
    if reader.metadata:
        writer.add_metadata(reader.metadata)
    writer.add_metadata({WATERMARK_FLAG: watermark_text})

    with open(output_pdf, "wb") as f:
        writer.write(f)
    print(f"Successfully saved to: {output_pdf}")

def main():
    input_folder = "./pdfs"
    output_folder = "./outputs"
    for file in os.listdir(input_folder):
        if file.lower().endswith(".pdf"):
            input_file = os.path.join(input_folder, file)
            output_file = os.path.join(output_folder, file)
            add_watermark(input_file, output_file, WATERMARK_TEXT)

if __name__ == "__main__":
    main()
