#!/usr/bin/env python
"""
Generate static fonts from Space Grotesk Variable Font with different weights.
This script creates separate font files for Light, Regular, Medium, SemiBold, and Bold weights.
"""
import os
import subprocess
from fontTools.ttLib import TTFont

_REPO_FONTS = os.path.join(os.path.dirname(__file__), 'fonts')

# Where to look for the Space Grotesk variable font, in priority order:
# 1. SPACE_GROTESK_VF env var (explicit override)
# 2. macOS user fonts
# 3. common Linux locations
# 4. the copy bundled in this repo (always present)
VF_CANDIDATES = [
    os.environ.get('SPACE_GROTESK_VF'),
    os.path.expanduser('~/Library/Fonts/SpaceGrotesk-VariableFont_wght.ttf'),
    '/usr/share/fonts/truetype/spacegrotesk/SpaceGrotesk-VariableFont_wght.ttf',
    os.path.expanduser('~/.local/share/fonts/SpaceGrotesk-VariableFont_wght.ttf'),
    os.path.join(_REPO_FONTS, 'SpaceGrotesk-VariableFont_wght.ttf'),
]


def find_variable_font():
    """Return the first existing variable-font path from VF_CANDIDATES."""
    for path in VF_CANDIDATES:
        if path and os.path.isfile(path):
            return path
    raise FileNotFoundError(
        "Space Grotesk variable font not found. Set SPACE_GROTESK_VF or place it in fonts/."
    )


def main():
    input_font = find_variable_font()

    # Output directory for generated fonts
    output_dir = _REPO_FONTS
    os.makedirs(output_dir, exist_ok=True)

    # Define weights to generate (Space Grotesk weight range: 300-700)
    weights = {
        'Light': (300, 'Light'),
        'Regular': (400, 'Regular'),
        'Medium': (500, 'Medium'),
        'SemiBold': (600, 'SemiBold'),
        'Bold': (700, 'Bold')
    }

    print(f"Generating static fonts from Variable Font: {input_font}\n")

    for weight_name, (weight_value, subfamily) in weights.items():
        output_file = os.path.join(output_dir, f'SpaceGrotesk-{weight_name}.ttf')

        # Use fonttools CLI to generate static font instance
        cmd = [
            'fonttools', 'varLib.instancer',
            input_font,
            f'wght={weight_value}',
            '-o', output_file
        ]

        result = subprocess.run(cmd, capture_output=True, text=True)

        if result.returncode != 0:
            print(f"✗ Failed to generate {weight_name}: {result.stderr}")
            continue

        # Fix font name table (fonttools doesn't set it correctly)
        font = TTFont(output_file)
        name_table = font['name']

        family_name = "Space Grotesk"
        full_name = f"Space Grotesk {weight_name}"
        postscript_name = f"SpaceGrotesk-{weight_name}"

        # Update font names for Windows platform
        name_table.setName(family_name, 1, 3, 1, 0x409)      # Font Family
        name_table.setName(subfamily, 2, 3, 1, 0x409)        # Subfamily
        name_table.setName(full_name, 4, 3, 1, 0x409)        # Full name
        name_table.setName(postscript_name, 6, 3, 1, 0x409)  # PostScript name

        # Update font names for Mac platform
        name_table.setName(family_name, 1, 1, 0, 0)
        name_table.setName(subfamily, 2, 1, 0, 0)
        name_table.setName(full_name, 4, 1, 0, 0)
        name_table.setName(postscript_name, 6, 1, 0, 0)

        # Update weight class in OS/2 table
        if 'OS/2' in font:
            font['OS/2'].usWeightClass = weight_value

        font.save(output_file)
        font.close()

        print(f"✓ Generated {weight_name} (wght={weight_value}): {output_file}")

    print(f"\nComplete! All fonts saved to {output_dir}/")


if __name__ == "__main__":
    main()
